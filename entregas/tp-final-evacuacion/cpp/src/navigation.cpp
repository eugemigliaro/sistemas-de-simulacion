#include "tpf/navigation.hpp"

#include <algorithm>
#include <array>
#include <cmath>
#include <numbers>

namespace tpf {
namespace {

// Versor de z, o `fallback` si z es (casi) nulo.
Vec2 normalized(const Vec2& z, const Vec2& fallback) noexcept {
    const double length = norm(z);
    return length > 1e-12 ? (1.0 / length) * z : fallback;
}

// Lado mínimo de las celdas de la grilla de vecinos: R (helbing) o d_vis (vicsek).
int cell_count(const Params& p) noexcept {
    const double radius = p.herd_model == HerdModel::Vicsek ? p.visibility : p.herd_radius;
    return std::isfinite(radius) ? std::max(1, static_cast<int>(p.side / radius)) : 1;
}

}  // namespace

Vec2 avoid_walls(const Room& room, const Vec2& position, const Vec2& e, const Vec2& velocity, double visibility) {
    struct Seen {
        double distance;
        Vec2 n;  // de la pared hacia el agente
    };
    std::array<Seen, std::tuple_size_v<decltype(room.walls)>> seen{};
    std::size_t count = 0;
    for (const Segment& wall : room.walls) {
        const Vec2 offset = position - closest_point(wall, position);
        const double distance = norm(offset);
        if (distance <= 0.0 || distance >= visibility) continue;
        seen[count++] = {distance, (1.0 / distance) * offset};
    }
    // Orden por distancia (inserción: son a lo sumo 5).
    for (std::size_t j = 1; j < count; ++j) {
        for (std::size_t m = j; m > 0 && seen[m].distance < seen[m - 1].distance; --m) std::swap(seen[m], seen[m - 1]);
    }
    constexpr double slack = 1e-9;
    constexpr double tie = 1e-12;
    // Con las k paredes más cercanas: si e no se acerca a ninguna, queda e; si no, la más
    // cercana a e es un extremo del arco permitido, que es una de las tangentes.
    for (std::size_t k = count + 1; k-- > 0;) {
        auto allowed = [&](const Vec2& d) {
            for (std::size_t j = 0; j < k; ++j) {
                if (dot(d, seen[j].n) < -slack) return false;
            }
            return true;
        };
        if (allowed(e)) return e;
        bool found = false;
        Vec2 best{};
        double best_e = 0.0;
        double best_v = 0.0;
        for (std::size_t j = 0; j < k; ++j) {
            const Vec2 t{-seen[j].n.y, seen[j].n.x};
            for (const Vec2& c : {t, Vec2{-t.x, -t.y}}) {
                if (!allowed(c)) continue;
                const double along_e = dot(c, e);
                const double along_v = dot(c, velocity);
                if (!found || along_e > best_e + tie || (std::abs(along_e - best_e) <= tie && along_v > best_v + tie)) {
                    found = true;
                    best = c;
                    best_e = along_e;
                    best_v = along_v;
                }
            }
        }
        if (found) return best;
    }
    return e;  // no se llega: con k = 0, e siempre está permitida
}

Navigation::Navigation(const Params& p, const Room& room)
    : params_(p),
      room_(room),
      cells_(cell_count(p)),
      head_(),
      next_(static_cast<std::size_t>(p.agents), -1),
      direction_(static_cast<std::size_t>(p.agents)),
      updated_(static_cast<std::size_t>(p.agents)),
      anchor_(static_cast<std::size_t>(p.agents)),
      reflected_(static_cast<std::size_t>(p.agents), 0),
      vicsek_(static_cast<std::size_t>(p.agents)),
      rng_(p.seed ^ 0x2545f4914f6cdd1dull) {
    // Celdas de lado >= R (o d_vis) sobre la sala: los vecinos están en la celda o en las 8 de alrededor.
    cell_size_ = p.side / cells_;
    head_.assign(static_cast<std::size_t>(cells_ * cells_), -1);
}

bool Navigation::update_sight(std::vector<Agent>& agents, const std::vector<std::size_t>& active, double time,
                              Writer& writer) const {
    bool changed = false;
    for (std::size_t i : active) {
        Agent& a = agents[i];
        if (a.sees_door) continue;
        if (a.outside || room_.door_distance(a.position) < params_.visibility) {
            a.sees_door = true;
            writer.seen(time, i);
            changed = true;
        }
    }
    return changed;
}

void Navigation::anchor(const std::vector<Agent>& agents) {
    for (std::size_t i = 0; i < agents.size(); ++i) anchor_[i] = agents[i].position;
    std::fill(reflected_.begin(), reflected_.end(), 0);
}

void Navigation::start(std::vector<Agent>& agents, const std::vector<std::size_t>& active) {
    anchor(agents);
    if (params_.herd_model != HerdModel::Vicsek) return;
    for (std::size_t i = 0; i < agents.size(); ++i) vicsek_[i] = agents[i].heading;
    steer(agents, active);
}

bool Navigation::steer(std::vector<Agent>& agents, const std::vector<std::size_t>& active) {
    if (params_.herd_model != HerdModel::Vicsek || !std::isfinite(params_.visibility)) return false;
    bool changed = false;
    for (std::size_t i : active) {
        Agent& a = agents[i];
        if (a.sees_door || a.outside) continue;
        const Vec2 e = avoid_walls(room_, a.position, vicsek_[i], a.velocity, params_.visibility);
        if (norm_squared(e - a.heading) > 1e-24) {
            a.heading = e;
            a.own = e;
            changed = true;
        }
    }
    return changed;
}

Vec2 Navigation::rotate_noise(const Vec2& e) {
    const double eta = params_.herd_noise;
    if (eta <= 0.0) return e;
    const double angle = eta * (static_cast<double>(rng_() >> 11) * 0x1.0p-53 - 0.5);
    const double c = std::cos(angle);
    const double s = std::sin(angle);
    return {c * e.x - s * e.y, s * e.x + c * e.y};
}

void Navigation::fill_grid(const std::vector<Agent>& agents, const std::vector<std::size_t>& active) {
    std::fill(head_.begin(), head_.end(), -1);
    for (std::size_t i : active) {
        const Agent& a = agents[i];
        if (a.outside) continue;
        const auto cx = std::clamp(static_cast<int>(std::floor(a.position.x / cell_size_)), 0, cells_ - 1);
        const auto cy = std::clamp(static_cast<int>(std::floor(a.position.y / cell_size_)), 0, cells_ - 1);
        const auto cell = static_cast<std::size_t>(cy * cells_ + cx);
        next_[i] = head_[cell];
        head_[cell] = static_cast<int>(i);
    }
}

void Navigation::herd_vicsek(std::vector<Agent>& agents, const std::vector<std::size_t>& active) {
    if (!std::isfinite(params_.visibility)) return;
    fill_grid(agents, active);
    const double radius_squared = params_.visibility * params_.visibility;
    for (std::size_t i : active) {
        const Agent& a = agents[i];
        if (a.outside || a.sees_door) continue;
        const int cx = std::clamp(static_cast<int>(std::floor(a.position.x / cell_size_)), 0, cells_ - 1);
        const int cy = std::clamp(static_cast<int>(std::floor(a.position.y / cell_size_)), 0, cells_ - 1);
        Vec2 sum{};  // él incluido (distancia 0)
        for (int y = std::max(0, cy - 1); y <= std::min(cells_ - 1, cy + 1); ++y) {
            for (int x = std::max(0, cx - 1); x <= std::min(cells_ - 1, cx + 1); ++x) {
                for (int j = head_[static_cast<std::size_t>(y * cells_ + x)]; j >= 0;
                     j = next_[static_cast<std::size_t>(j)]) {
                    const auto k = static_cast<std::size_t>(j);
                    if (norm_squared(agents[k].position - a.position) < radius_squared) sum += agents[k].velocity;
                }
            }
        }
        updated_[i] = normalized(sum, vicsek_[i]);
    }
    for (std::size_t i : active) {
        const Agent& a = agents[i];
        if (a.outside || a.sees_door) continue;
        vicsek_[i] = rotate_noise(updated_[i]);
    }
}

Vec2 Navigation::random_direction() {
    const double angle = 2.0 * std::numbers::pi * (static_cast<double>(rng_() >> 11) * 0x1.0p-53);
    return {std::cos(angle), std::sin(angle)};
}

bool Navigation::reflect(std::vector<Agent>& agents, const std::vector<std::size_t>& active) {
    bool changed = false;
    for (std::size_t i : active) {
        Agent& a = agents[i];
        if (a.sees_door || a.outside) continue;
        for (const Segment& wall : room_.walls) {
            const Vec2 offset = a.position - closest_point(wall, a.position);
            const double distance = norm(offset);
            if (distance <= 0.0 || distance - a.radius >= params_.reflect_gap) continue;
            const Vec2 n = (1.0 / distance) * offset;  // de la pared hacia el agente
            auto bounce = [&](Vec2& e) {
                const double towards = dot(e, n);
                if (towards >= 0.0) return false;  // ya se aleja de esta pared
                e = normalized(e - (2.0 * towards) * n, e);
                return true;
            };
            if (bounce(a.heading)) {
                changed = true;
                reflected_[i] = 1;
            }
            if (params_.herd_memory) {
                a.own = a.heading;
            } else {
                bounce(a.own);
            }
        }
    }
    return changed;
}

void Navigation::herd(std::vector<Agent>& agents, const std::vector<std::size_t>& active) {
    if (params_.herd_model == HerdModel::Vicsek) {
        herd_vicsek(agents, active);
        return;
    }
    const double p = params_.panic;
    const double v_min = params_.herd_frustration;
    const bool motion = params_.herd_motion;
    if (p <= 0.0 && params_.herd_noise <= 0.0 && v_min <= 0.0 && !(motion && params_.herd_memory)) return;
    auto cell_of = [&](double coordinate) {
        return std::clamp(static_cast<int>(std::floor(coordinate / cell_size_)), 0, cells_ - 1);
    };
    // Grilla con los agentes adentro de la sala y lo que ven de cada uno: su dirección
    // deseada actual o, con marcha, su desplazamiento desde la revisión anterior.
    std::fill(head_.begin(), head_.end(), -1);
    bool anyone_blind = false;
    for (std::size_t i : active) {
        const Agent& a = agents[i];
        if (a.outside) continue;
        direction_[i] = motion ? a.position - anchor_[i] : desired_direction(room_, a);
        anyone_blind = anyone_blind || !a.sees_door;
        const auto cell = static_cast<std::size_t>(cell_of(a.position.y) * cells_ + cell_of(a.position.x));
        next_[i] = head_[cell];
        head_[cell] = static_cast<int>(i);
    }
    if (!anyone_blind) {
        anchor(agents);
        return;
    }
    const double radius_squared = params_.herd_radius * params_.herd_radius;
    for (std::size_t i : active) {
        Agent& a = agents[i];  // en este bucle solo cambia `own` al sortear (los vecinos leen direction_)
        if (a.outside || a.sees_door) continue;
        const int cx = cell_of(a.position.x);
        const int cy = cell_of(a.position.y);
        Vec2 sum{};
        int neighbours = 0;
        for (int y = std::max(0, cy - 1); y <= std::min(cells_ - 1, cy + 1); ++y) {
            for (int x = std::max(0, cx - 1); x <= std::min(cells_ - 1, cx + 1); ++x) {
                for (int j = head_[static_cast<std::size_t>(y * cells_ + x)]; j >= 0;
                     j = next_[static_cast<std::size_t>(j)]) {
                    const auto k = static_cast<std::size_t>(j);
                    if (k == i || norm_squared(agents[k].position - a.position) >= radius_squared) continue;
                    sum += direction_[k];
                    ++neighbours;
                }
            }
        }
        const Vec2 moved = a.position - anchor_[i];
        Vec2 base = params_.herd_memory ? a.heading : a.own;
        if (params_.herd_memory && motion && !reflected_[i]) base = normalized(moved, base);
        if (v_min > 0.0 && !reflected_[i] && norm(moved) < v_min * params_.decision_dt) {
            base = random_direction();  // frustración: no avanza, prueba otro rumbo
            a.own = base;               // sin memoria, es su nueva dirección propia fija
        }
        if (neighbours == 0 || norm(sum) <= 1e-12 || p <= 0.0) {
            updated_[i] = base;
        } else {
            const Vec2 average = (1.0 / norm(sum)) * sum;
            updated_[i] = normalized((1.0 - p) * base + p * average, base);
        }
    }
    const double eta = params_.herd_noise;
    for (std::size_t i : active) {
        Agent& a = agents[i];
        if (a.outside || a.sees_door) continue;
        Vec2 e = updated_[i];
        if (eta > 0.0) {
            const double angle = eta * (static_cast<double>(rng_() >> 11) * 0x1.0p-53 - 0.5);
            const double c = std::cos(angle);
            const double s = std::sin(angle);
            e = {c * e.x - s * e.y, s * e.x + c * e.y};
        }
        a.heading = e;
        if (params_.herd_memory) a.own = e;
    }
    anchor(agents);
}

}  // namespace tpf
