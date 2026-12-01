#include "tpf/navigation.hpp"

#include <algorithm>
#include <cmath>

namespace tpf {
namespace {

// Versor de z, o `fallback` si z es (casi) nulo.
Vec2 normalized(const Vec2& z, const Vec2& fallback) noexcept {
    const double length = norm(z);
    return length > 1e-12 ? (1.0 / length) * z : fallback;
}

}  // namespace

Navigation::Navigation(const Params& p, const Room& room)
    : params_(p),
      room_(room),
      cells_(std::max(1, static_cast<int>(p.side / p.herd_radius))),
      head_(),
      next_(static_cast<std::size_t>(p.agents), -1),
      direction_(static_cast<std::size_t>(p.agents)),
      updated_(static_cast<std::size_t>(p.agents)),
      rng_(p.seed ^ 0x2545f4914f6cdd1dull) {
    // Celdas de lado >= R sobre la sala: los vecinos están en la celda o en las 8 de alrededor.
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

bool Navigation::reflect(std::vector<Agent>& agents, const std::vector<std::size_t>& active) const {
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
            changed = bounce(a.heading) || changed;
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
    const double p = params_.panic;
    if (p <= 0.0 && params_.herd_noise <= 0.0) return;
    auto cell_of = [&](double coordinate) {
        return std::clamp(static_cast<int>(std::floor(coordinate / cell_size_)), 0, cells_ - 1);
    };
    // Grilla con los agentes adentro de la sala y sus direcciones deseadas actuales.
    std::fill(head_.begin(), head_.end(), -1);
    bool anyone_blind = false;
    for (std::size_t i : active) {
        const Agent& a = agents[i];
        if (a.outside) continue;
        direction_[i] = desired_direction(room_, a);
        anyone_blind = anyone_blind || !a.sees_door;
        const auto cell = static_cast<std::size_t>(cell_of(a.position.y) * cells_ + cell_of(a.position.x));
        next_[i] = head_[cell];
        head_[cell] = static_cast<int>(i);
    }
    if (!anyone_blind) return;
    const double radius_squared = params_.herd_radius * params_.herd_radius;
    for (std::size_t i : active) {
        const Agent& a = agents[i];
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
        const Vec2 base = params_.herd_memory ? a.heading : a.own;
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
}

}  // namespace tpf
