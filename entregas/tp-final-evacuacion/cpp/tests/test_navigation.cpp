// Fuerza social, visibilidad, reflexión de la dirección propia, regla de manada y
// criterio de atasco del TP final.
#include <cmath>
#include <numbers>
#include <random>
#include <stdexcept>
#include <sstream>
#include <string>
#include <vector>

#include "test_support.hpp"
#include "tpf/navigation.hpp"
#include "tpf/setup.hpp"
#include "tpf/sfm.hpp"
#include "tpf/simulation.hpp"

using namespace tpf;

namespace {

Agent agent_at(Vec2 position, double radius = 0.2, double mass = 80.0) {
    Agent a;
    a.position = position;
    a.radius = radius;
    a.mass = mass;
    return a;
}

// Fuerza (sin el término de deseo) sobre cada agente: con v = v_d e el deseo se anula.
std::vector<Vec2> forces_on(const Params& p, const Room& room, std::vector<Agent>& agents) {
    std::vector<std::size_t> all;
    for (std::size_t i = 0; i < agents.size(); ++i) {
        all.push_back(i);
        agents[i].velocity = p.desired_speed * desired_direction(room, agents[i]);
    }
    ForceField field(p, room);
    field.find_contacts(agents, all);
    std::vector<Vec2> out(agents.size());
    field.accelerations(agents, all, out);
    for (std::size_t i = 0; i < agents.size(); ++i) out[i] = agents[i].mass * out[i];
    return out;
}

int count_lines(const std::string& text, const std::string& prefix) {
    std::istringstream in(text);
    int count = 0;
    for (std::string line; std::getline(in, line);) count += line.starts_with(prefix) ? 1 : 0;
    return count;
}

}  // namespace

int main() {
    Params p;
    p.agents = 3;
    p.side = 20.0;
    const Room room(p);

    // ---------------------------------------------------------------- fuerza social
    {
        // Dos agentes a 0,3 m de separación entre bordes: A e^{-0,3/B} sobre la recta, opuestas.
        std::vector<Agent> agents{agent_at({10.0, 10.0}), agent_at({10.7, 10.0})};
        const auto f = forces_on(p, room, agents);
        const double expected = p.social_a * std::exp(-0.3 / p.social_b);
        CHECK_NEAR(f[0].x, -expected, 1e-9);
        CHECK_NEAR(f[0].y, 0.0, 1e-12);
        CHECK_NEAR(f[1].x, expected, 1e-9);
        // Más allá del corte (1 m entre bordes) no hay fuerza.
        std::vector<Agent> far{agent_at({10.0, 10.0}), agent_at({11.45, 10.0})};
        const auto g = forces_on(p, room, far);
        CHECK_NEAR(g[0].x, 0.0, 1e-15);
        // Con A = 0, nada (modelo del TP5).
        Params q = p;
        q.social_a = 0.0;
        const Room room_q(q);
        std::vector<Agent> again{agent_at({10.0, 10.0}), agent_at({10.7, 10.0})};
        const auto h = forces_on(q, room_q, again);
        CHECK_NEAR(h[0].x, 0.0, 1e-15);
        // Pared izquierda a 0,2 m del borde: A e^{-0,2/B} hacia +x.
        std::vector<Agent> wall{agent_at({0.4, 10.0})};
        const auto w = forces_on(p, room, wall);
        CHECK_NEAR(w[0].x, p.social_a * std::exp(-0.2 / p.social_b), 1e-9);
        CHECK_NEAR(w[0].y, 0.0, 1e-12);
        // En contacto se suman la social y el resorte: k xi + A e^{xi/B}.
        std::vector<Agent> touching{agent_at({10.0, 10.0}), agent_at({10.38, 10.0})};
        const auto c = forces_on(p, room, touching);
        const double xi = 0.02;
        CHECK_NEAR(-c[0].x, p.kn * xi + p.social_a * std::exp(xi / p.social_b), 1e-6);
    }

    // ---------------------------------------------------------------- visibilidad
    {
        Params q = p;
        q.visibility = 3.0;
        const Room room_q(q);
        Navigation navigation(q, room_q);
        std::vector<Agent> agents{agent_at({10.0, 2.0}), agent_at({10.0, 5.0}), agent_at({2.0, 1.0})};
        for (Agent& a : agents) a.sees_door = false;
        std::ostringstream out;
        Writer writer(&out);
        const std::vector<std::size_t> all{0, 1, 2};
        CHECK(navigation.update_sight(agents, all, 1.5, writer));
        CHECK(agents[0].sees_door);   // a 2 m de la puerta
        CHECK(!agents[1].sees_door);  // a 5 m
        CHECK(!agents[2].sees_door);  // cerca de la pared, pero a 7,6 m de la puerta
        CHECK(out.str() == "seen 1.500000 0\n");
        CHECK(!navigation.update_sight(agents, all, 2.0, writer));  // nadie más
        // Al que ve la puerta lo guía la puerta; al otro, su dirección propia.
        agents[1].heading = {1.0, 0.0};
        CHECK(desired_direction(room_q, agents[1]) == (Vec2{1.0, 0.0}));
        CHECK_NEAR(desired_direction(room_q, agents[0]).y, -1.0, 1e-12);
    }

    // ---------------------------------------------------------------- reflexión
    {
        Params q = p;
        q.agents = 4;
        const Room room_q(q);
        Navigation navigation(q, room_q);
        std::vector<Agent> agents{agent_at({8.0, 19.5}), agent_at({8.0, 19.5}), agent_at({8.0, 10.0}),
                                  agent_at({0.5, 19.5})};
        for (Agent& a : agents) a.sees_door = false;
        const double s = std::sqrt(0.5);
        agents[0].heading = {s, s};    // hacia la pared de arriba: se refleja a (s, -s)
        agents[1].heading = {s, -s};   // ya se aleja: no cambia
        agents[2].heading = {0.0, 1.0};  // lejos de las paredes: no cambia
        agents[3].heading = {-s, s};   // en la esquina: se refleja en las dos paredes
        const std::vector<std::size_t> all{0, 1, 2, 3};
        CHECK(navigation.reflect(agents, all));
        CHECK_NEAR(agents[0].heading.x, s, 1e-12);
        CHECK_NEAR(agents[0].heading.y, -s, 1e-12);
        CHECK_NEAR(agents[1].heading.y, -s, 1e-12);
        CHECK_NEAR(agents[2].heading.y, 1.0, 1e-12);
        CHECK_NEAR(agents[3].heading.x, s, 1e-12);
        CHECK_NEAR(agents[3].heading.y, -s, 1e-12);
        agents[0].sees_door = true;  // el que ve la puerta no se refleja
        agents[0].heading = {0.0, 1.0};
        navigation.reflect(agents, all);
        CHECK_NEAR(agents[0].heading.y, 1.0, 1e-12);
    }

    // ---------------------------------------------------------------- manada
    {
        Params q = p;
        q.agents = 4;
        q.panic = 1.0;
        q.visibility = 3.0;
        const Room room_q(q);
        Navigation navigation(q, room_q);
        // 0 y 1 no ven la puerta; 2 la ve (a 1,5 m); 3 está a más de R = 5 m de 0.
        std::vector<Agent> agents{agent_at({10.0, 4.0}), agent_at({12.0, 4.0}), agent_at({10.0, 1.5}),
                                  agent_at({16.0, 4.0})};
        agents[0].sees_door = false;
        agents[1].sees_door = false;
        agents[3].sees_door = false;
        agents[0].heading = {1.0, 0.0};
        agents[1].heading = {0.0, 1.0};
        agents[3].heading = {-1.0, 0.0};
        const std::vector<std::size_t> all{0, 1, 2, 3};
        navigation.herd(agents, all);
        // p = 1: 0 copia la dirección media de 1 (norte) y 2 (sur, hacia la puerta): se anulan
        // y conserva la suya; 1 promedia a 0 (este), 2 (hacia la puerta) y 3 (oeste).
        CHECK_NEAR(agents[0].heading.x, 1.0, 1e-12);
        const Vec2 door_from_2 = desired_direction(room_q, agents[2]);
        const Vec2 sum1 = Vec2{1.0, 0.0} + door_from_2 + Vec2{-1.0, 0.0};
        CHECK_NEAR(agents[1].heading.x, sum1.x / norm(sum1), 1e-12);
        CHECK_NEAR(agents[1].heading.y, sum1.y / norm(sum1), 1e-12);
        // 3 solo tiene a 1 a menos de 5 m (sincrónico: con la dirección vieja de 1, el norte).
        CHECK_NEAR(agents[3].heading.y, 1.0, 1e-12);

        // p = 0,5 con un solo vecino: Norm(0,5 e + 0,5 e_j).
        Params r = q;
        r.panic = 0.5;
        const Room room_r(r);
        Navigation half(r, room_r);
        std::vector<Agent> pair{agent_at({10.0, 10.0}), agent_at({11.0, 10.0})};
        for (Agent& a : pair) a.sees_door = false;
        pair[0].heading = {1.0, 0.0};
        pair[1].heading = {0.0, 1.0};
        half.herd(pair, {0, 1});
        CHECK_NEAR(pair[0].heading.x, std::sqrt(0.5), 1e-12);
        CHECK_NEAR(pair[0].heading.y, std::sqrt(0.5), 1e-12);
        // p = 0: nada cambia.
        Params z = q;
        z.panic = 0.0;
        const Room room_z(z);
        Navigation none(z, room_z);
        none.herd(pair, {0, 1});
        CHECK_NEAR(pair[0].heading.x, std::sqrt(0.5), 1e-12);
    }

    // ---------------------------------------------------------------- frustración (variante A)
    {
        Params q = p;
        q.agents = 3;
        q.panic = 0.0;  // sin manada: solo la frustración
        q.herd_frustration = 0.15;
        const Room room_q(q);
        Navigation navigation(q, room_q);
        // 0 no se mueve; 1 avanza 0,5 m en el intervalo (1 m/s); 2 no se mueve, pero se refleja.
        std::vector<Agent> agents{agent_at({5.0, 10.0}), agent_at({10.0, 10.0}), agent_at({8.0, 19.5})};
        for (Agent& a : agents) {
            a.sees_door = false;
            a.heading = a.own = {1.0, 0.0};
        }
        agents[2].heading = agents[2].own = {0.0, 1.0};  // hacia la pared de arriba
        const std::vector<std::size_t> all{0, 1, 2};
        navigation.anchor(agents);
        agents[1].position.x += 0.5;
        CHECK(navigation.reflect(agents, all));
        navigation.herd(agents, all);
        CHECK(agents[0].heading != (Vec2{1.0, 0.0}));            // sorteó otra
        CHECK_NEAR(norm(agents[0].heading), 1.0, 1e-12);
        CHECK(agents[0].own == agents[0].heading);
        CHECK(agents[1].heading == (Vec2{1.0, 0.0}));            // avanza: no cambia
        CHECK_NEAR(agents[2].heading.y, -1.0, 1e-12);            // reflejada, no sorteada
        // En la revisión siguiente el 2 sigue sin moverse y ya no se acaba de reflejar: sortea.
        agents[1].position.x += 0.5;
        navigation.herd(agents, all);
        CHECK(agents[1].heading == (Vec2{1.0, 0.0}));
        CHECK(std::abs(agents[2].heading.y + 1.0) > 1e-9);
        CHECK_NEAR(norm(agents[2].heading), 1.0, 1e-12);
        // Sin memoria, el sorteo reemplaza la dirección propia fija.
        Params f = q;
        f.herd_memory = false;
        const Room room_f(f);
        Navigation fixed(f, room_f);
        std::vector<Agent> one{agent_at({5.0, 10.0})};
        one[0].sees_door = false;
        one[0].heading = one[0].own = {1.0, 0.0};
        fixed.anchor(one);
        fixed.herd(one, {0});
        CHECK(one[0].own != (Vec2{1.0, 0.0}));
        CHECK(one[0].own == one[0].heading);
    }

    // ---------------------------------------------------------------- marcha (variante B)
    {
        Params q = p;
        q.agents = 3;
        q.panic = 1.0;
        q.herd_motion = true;
        const Room room_q(q);
        Navigation navigation(q, room_q);
        // Los vecinos de 0 quieren ir al norte, pero 1 se movió 0,6 m al este y 2 apenas
        // 0,05 m al norte: con p = 1, 0 sigue la suma de los desplazamientos.
        std::vector<Agent> agents{agent_at({10.0, 10.0}), agent_at({11.0, 10.0}), agent_at({10.0, 11.0})};
        for (Agent& a : agents) {
            a.sees_door = false;
            a.heading = a.own = {0.0, 1.0};
        }
        navigation.anchor(agents);
        agents[1].position.x += 0.6;
        agents[2].position.y += 0.05;
        navigation.herd(agents, {0, 1, 2});
        const Vec2 sum{0.6, 0.05};
        CHECK_NEAR(agents[0].heading.x, sum.x / norm(sum), 1e-12);
        CHECK_NEAR(agents[0].heading.y, sum.y / norm(sum), 1e-12);

        // Con memoria, la dirección propia es la de su propio desplazamiento: 0 quería ir al
        // este pero se movió al norte; su vecino se movió al este. p = 0,5: Norm(norte + este).
        Params r = q;
        r.panic = 0.5;
        const Room room_r(r);
        Navigation half(r, room_r);
        std::vector<Agent> pair{agent_at({10.0, 10.0}), agent_at({11.0, 10.0})};
        for (Agent& a : pair) {
            a.sees_door = false;
            a.heading = a.own = {1.0, 0.0};
        }
        half.anchor(pair);
        pair[0].position.y += 0.4;
        pair[1].position.x += 0.4;
        half.herd(pair, {0, 1});
        CHECK_NEAR(pair[0].heading.x, std::sqrt(0.5), 1e-12);
        CHECK_NEAR(pair[0].heading.y, std::sqrt(0.5), 1e-12);

        // Con p = 0 y sin frustración igual revisa: la dirección propia sigue a la marcha.
        Params z = q;
        z.panic = 0.0;
        const Room room_z(z);
        Navigation alone(z, room_z);
        std::vector<Agent> one{agent_at({10.0, 10.0})};
        one[0].sees_door = false;
        one[0].heading = one[0].own = {1.0, 0.0};
        alone.anchor(one);
        one[0].position += Vec2{0.0, -0.3};
        alone.herd(one, {0});
        CHECK_NEAR(one[0].heading.y, -1.0, 1e-12);
    }

    // ---------------------------------------------------------------- vicsek: paredes
    {
        // Sala de 20 m; la puerta va de x = 9,6 a 10,4 m en y = 0.
        const double s = std::sqrt(0.5);
        Vec2 e = avoid_walls(room, {10.0, 10.0}, {0.0, -1.0}, {}, 5.0);  // no ve ninguna pared
        CHECK(e == (Vec2{0.0, -1.0}));
        e = avoid_walls(room, {15.0, 3.0}, {s, -s}, {}, 5.0);  // ve la de abajo y va en diagonal: paralela
        CHECK_NEAR(e.x, 1.0, 1e-12);
        CHECK_NEAR(e.y, 0.0, 1e-12);
        e = avoid_walls(room, {15.0, 3.0}, {s, s}, {}, 5.0);  // se aleja: no cambia
        CHECK_NEAR(e.x, s, 1e-12);
        CHECK_NEAR(e.y, s, 1e-12);
        e = avoid_walls(room, {15.0, 3.0}, {0.0, -1.0}, {-0.1, -1.5}, 5.0);  // de frente: el lado de su velocidad
        CHECK_NEAR(e.x, -1.0, 1e-12);
        CHECK_NEAR(e.y, 0.0, 1e-12);
        e = avoid_walls(room, {15.0, 3.0}, {0.0, -1.0}, {0.1, -1.5}, 5.0);
        CHECK_NEAR(e.x, 1.0, 1e-12);
        // Esquina: baja pegado a la pared izquierda (a 2 m) y ve la de abajo (a 3 m). Volver
        // hacia la izquierda no está permitido: dobla hacia la derecha, alejándose de la esquina.
        e = avoid_walls(room, {2.0, 3.0}, {0.0, -1.0}, {0.0, -1.5}, 5.0);
        CHECK_NEAR(e.x, 1.0, 1e-12);
        CHECK_NEAR(e.y, 0.0, 1e-12);
        // En el centro con d_vis = 15 ve las cinco paredes y ninguna dirección las evita a
        // todas: deja de contar los dos tramos de abajo (a 10,008 m) y puede bajar.
        e = avoid_walls(room, {10.0, 10.0}, {0.0, -1.0}, {}, 15.0);
        CHECK_NEAR(e.y, -1.0, 1e-12);
        e = avoid_walls(room, {10.0, 10.0}, {1.0, 0.0}, {}, 15.0);  // hacia la derecha no: baja
        CHECK_NEAR(e.x, 0.0, 1e-12);
        CHECK_NEAR(e.y, -1.0, 1e-12);
    }

    // ---------------------------------------------------------------- vicsek: revisión
    {
        Params q = p;
        q.agents = 5;
        q.herd_model = HerdModel::Vicsek;
        q.visibility = 3.0;
        const Room room_q(q);
        Navigation navigation(q, room_q);
        // 0, 1 y 2 están a menos de 3 m entre sí; 3 está lejos y solo; 4 está quieto y solo.
        // 1 ve la puerta: no se revisa, pero cuenta como vecino. 2 camina lento, pero su
        // versor pesa uno, como el de los demás.
        std::vector<Agent> agents{agent_at({10.0, 10.0}), agent_at({11.0, 10.0}), agent_at({10.0, 12.0}),
                                  agent_at({16.0, 10.0}), agent_at({5.0, 15.0})};
        for (Agent& a : agents) {
            a.sees_door = false;
            a.heading = a.own = {0.0, 1.0};
        }
        agents[1].sees_door = true;
        agents[0].velocity = {1.0, 0.0};
        agents[1].velocity = {0.0, 1.5};
        agents[2].velocity = {0.0, 0.1};
        agents[3].velocity = {-1.5, 0.0};
        agents[4].velocity = {0.0, 0.0};
        agents[4].heading = agents[4].own = {-1.0, 0.0};
        const std::vector<std::size_t> all{0, 1, 2, 3, 4};
        navigation.start(agents, all);
        navigation.herd(agents, all);
        CHECK(navigation.steer(agents, all));
        const Vec2 sum{1.0, 2.0};  // suma de versores, él incluido
        CHECK_NEAR(agents[0].heading.x, sum.x / norm(sum), 1e-12);
        CHECK_NEAR(agents[0].heading.y, sum.y / norm(sum), 1e-12);
        CHECK_NEAR(agents[2].heading.x, sum.x / norm(sum), 1e-12);  // 3 queda fuera de su alcance
        CHECK(agents[1].heading == (Vec2{0.0, 1.0}));               // ve la puerta: no se toca
        CHECK_NEAR(agents[3].heading.x, -1.0, 1e-12);               // solo: su propia velocidad
        CHECK_NEAR(agents[4].heading.x, -1.0, 1e-12);               // suma nula: la anterior
        CHECK(!navigation.steer(agents, all));                      // sin cambios hasta la próxima revisión

        // Ruido (escala del TP2): un agente solo que camina hacia +x gira a lo sumo eta pi por revisión.
        Params r = q;
        r.agents = 1;
        r.herd_noise = 0.2;
        const Room room_r(r);
        Navigation noisy(r, room_r);
        std::vector<Agent> one{agent_at({10.0, 10.0})};
        one[0].sees_door = false;
        one[0].heading = one[0].own = {1.0, 0.0};
        noisy.start(one, {0});
        bool bounded = true;
        bool moved = false;
        for (int k = 0; k < 200; ++k) {
            one[0].velocity = {1.5, 0.0};
            noisy.herd(one, {0});
            noisy.steer(one, {0});
            const double angle = std::atan2(one[0].heading.y, one[0].heading.x);
            bounded = bounded && std::abs(angle) <= 0.2 * std::numbers::pi + 1e-12;
            moved = moved || std::abs(angle) > 1e-6;
        }
        CHECK(bounded);
        CHECK(moved);

        // Opciones de Helbing con vicsek: error.
        Params bad = q;
        bad.panic = 0.5;
        CHECK_THROWS(std::invalid_argument, validate(bad));
        Params loud = q;
        loud.herd_noise = 1.5;  // fuera de [0, 1]
        CHECK_THROWS(std::invalid_argument, validate(loud));
    }

    // ---------------------------------------------------------------- manada: celdas contra todos los pares
    {
        // 150 agentes repartidos en varias celdas: la media vecindad tiene que encontrar los
        // mismos vecinos que comparar todos contra todos, con las dos reglas de manada.
        // Uno de cada cuatro ve la puerta; el último ya salió y no es vecino de nadie.
        std::mt19937_64 rng(7);
        std::uniform_real_distribution<double> coordinate(0.3, 19.7);
        std::uniform_real_distribution<double> turn(0.0, 2.0 * std::numbers::pi);
        std::vector<Agent> crowd;
        std::vector<std::size_t> all;
        for (std::size_t k = 0; k < 150; ++k) {
            Agent a = agent_at({coordinate(rng), coordinate(rng)});
            const double heading = turn(rng);
            const double walking = turn(rng);
            a.heading = a.own = {std::cos(heading), std::sin(heading)};
            a.velocity = {1.5 * std::cos(walking), 1.5 * std::sin(walking)};
            a.sees_door = k % 4 == 0;
            crowd.push_back(a);
            all.push_back(k);
        }
        crowd.back().outside = true;
        crowd.back().position = {crowd[1].position.x, crowd[1].position.y + 0.5};
        auto close = [&](std::size_t i, std::size_t k, double radius) {
            return !crowd[k].outside && norm_squared(crowd[k].position - crowd[i].position) < radius * radius;
        };
        auto blind = [&](std::size_t i) { return !crowd[i].outside && !crowd[i].sees_door; };

        Params v = p;
        v.agents = 150;
        v.herd_model = HerdModel::Vicsek;
        v.visibility = 3.0;
        const Room room_v(v);
        std::vector<Agent> agents = crowd;
        std::vector<Vec2> expected(agents.size());
        int pairs = 0;
        for (std::size_t i : all) {
            if (!blind(i)) continue;
            Vec2 sum{};
            for (std::size_t k : all) {
                if (!close(i, k, v.visibility)) continue;
                sum += (1.0 / norm(agents[k].velocity)) * agents[k].velocity;
                pairs += k != i ? 1 : 0;
            }
            expected[i] = avoid_walls(room_v, agents[i].position, (1.0 / norm(sum)) * sum, agents[i].velocity,
                                      v.visibility);
        }
        Navigation vicsek(v, room_v);
        vicsek.start(agents, all);
        vicsek.herd(agents, all);
        vicsek.steer(agents, all);
        bool same = pairs > 300;  // que haya vecinos de sobra en celdas distintas
        for (std::size_t i : all) {
            if (blind(i)) same = same && norm(agents[i].heading - expected[i]) < 1e-12;
        }
        CHECK(same);

        Params h = p;
        h.agents = 150;
        h.panic = 1.0;
        h.herd_radius = 3.0;
        const Room room_h(h);
        agents = crowd;
        pairs = 0;
        for (std::size_t i : all) {
            if (!blind(i)) continue;
            Vec2 sum{};
            for (std::size_t k : all) {
                if (k == i || !close(i, k, h.herd_radius)) continue;
                sum += desired_direction(room_h, agents[k]);
                ++pairs;
            }
            expected[i] = norm(sum) > 1e-12 ? (1.0 / norm(sum)) * sum : agents[i].heading;
        }
        Navigation helbing(h, room_h);
        helbing.herd(agents, all);
        same = pairs > 300;
        for (std::size_t i : all) {
            if (blind(i)) same = same && norm(agents[i].heading - expected[i]) < 1e-12;
        }
        CHECK(same);
    }

    // ---------------------------------------------------------------- vicsek: corrida chica
    {
        Params q;
        q.agents = 40;
        q.side = 12.0;
        q.seed = 3;
        q.visibility = 3.0;
        q.herd_model = HerdModel::Vicsek;
        q.herd_noise = 0.1;
        q.dt = 2e-3;
        q.t_max = 2000.0;
        std::ostringstream out;
        Writer writer(&out);
        const Summary s = simulate(q, initial_agents(q, Room(q)), writer);
        CHECK(s.exited + s.remaining == q.agents);
        CHECK(s.exited == q.agents);
        CHECK(count_lines(out.str(), "seen ") == q.agents);
    }

    // ---------------------------------------------------------------- estado inicial
    {
        Params q;
        q.agents = 200;
        q.seed = 11;
        Params blind = q;
        blind.visibility = 5.0;
        const auto all_see = initial_agents(q, Room(q));
        const auto some = initial_agents(blind, Room(blind));
        const Room room_b(blind);
        bool same = true;
        bool consistent = true;
        int seeing = 0;
        for (std::size_t i = 0; i < all_see.size(); ++i) {
            same = same && all_see[i].position == some[i].position && all_see[i].radius == some[i].radius &&
                   all_see[i].heading == some[i].heading;
            CHECK(all_see[i].sees_door);
            const bool near = room_b.door_distance(some[i].position) < 5.0;
            consistent = consistent && some[i].sees_door == near;
            consistent = consistent && norm(some[i].velocity - q.desired_speed * desired_direction(room_b, some[i])) < 1e-12;
            seeing += some[i].sees_door ? 1 : 0;
        }
        CHECK(same);  // d_vis no cambia ni posiciones, ni radios, ni direcciones propias
        CHECK(consistent);
        CHECK(seeing < 20);
    }

    // ---------------------------------------------------------------- corrida chica completa
    {
        Params q;
        q.agents = 40;
        q.side = 12.0;
        q.seed = 3;
        q.visibility = 3.0;
        q.panic = 0.5;
        q.dt = 2e-3;
        q.t_max = 2000.0;
        std::ostringstream out;
        Writer writer(&out);
        const Summary s = simulate(q, initial_agents(q, Room(q)), writer);
        CHECK(s.exited + s.remaining == q.agents);
        CHECK(s.exited > 0);
        // Todos los que salieron vieron la puerta antes, y cada uno se registra una sola vez.
        const int seen = count_lines(out.str(), "seen ");
        CHECK(seen >= s.exited && seen <= q.agents);
        std::istringstream in(out.str());
        std::vector<double> seen_at(static_cast<std::size_t>(q.agents), -1.0);
        bool ordered = true;
        for (std::string line; std::getline(in, line);) {
            std::istringstream fields(line);
            std::string kind;
            double t = 0.0;
            std::size_t id = 0;
            fields >> kind >> t >> id;
            if (kind == "seen") {
                ordered = ordered && seen_at[id] < 0.0;
                seen_at[id] = t;
            } else if (kind == "exit") {
                ordered = ordered && seen_at[id] >= 0.0 && seen_at[id] <= t;
            }
        }
        CHECK(ordered);
    }

    // ---------------------------------------------------------------- atasco y búsqueda
    {
        // Un agente que va y viene en horizontal, lejos de la puerta, nunca la ve: la corrida
        // llega a t_max sin marcarse como trabada aunque pasen más de clog_time sin salidas.
        Params q;
        q.agents = 1;
        q.side = 12.0;
        q.visibility = 1.0;
        q.dt = 2e-3;
        q.clog_time = 5.0;
        q.t_max = 30.0;
        std::vector<Agent> agents{agent_at({6.0, 6.0})};
        agents[0].sees_door = false;
        agents[0].heading = {1.0, 0.0};
        agents[0].velocity = q.desired_speed * agents[0].heading;
        std::ostringstream out;
        Writer writer(&out);
        const Summary s = simulate(q, agents, writer);
        CHECK(!s.clogged);
        CHECK_NEAR(s.end_time, 30.0, 1e-9);
        CHECK(s.remaining == 1);
        CHECK(count_lines(out.str(), "seen ") == 0);
    }
    {
        // Un agente que busca más de clog_time y recién después ve la puerta no está trabado:
        // el reloj del atasco arranca cuando la ve (antes se marcaba en ese mismo instante).
        Params q;
        q.agents = 1;
        q.side = 12.0;
        q.visibility = 1.0;
        q.dt = 2e-3;
        q.clog_time = 5.0;
        q.t_max = 60.0;
        std::vector<Agent> agents{agent_at({6.0, 11.5})};
        agents[0].sees_door = false;
        agents[0].heading = {0.0, -1.0};  // derecho hacia la puerta: la ve a los ~7 s
        agents[0].own = agents[0].heading;
        agents[0].velocity = q.desired_speed * agents[0].heading;
        std::ostringstream out;
        Writer writer(&out);
        const Summary s = simulate(q, agents, writer);
        CHECK(!s.clogged);
        CHECK(s.exited == 1);
        CHECK(s.end_time > 7.0 && s.end_time < 12.0);
    }
    return test::finish("test_navigation");
}
