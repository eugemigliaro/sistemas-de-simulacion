#include <cmath>

#include "test_support.hpp"
#include "tpf/collision.hpp"
#include "tpf/events.hpp"

using namespace tpf;

int main() {
    Params p;
    p.dt = 1e-4;
    p.social_a = 0.0;  // contacto puro, como el TP5
    // Choque frontal blando: elástico, dura medio período del resorte con la masa reducida.
    CollisionSetup head_on;
    const CollisionResult r = simulate_collision(p, head_on);
    const double mi = p.mass * std::pow(head_on.radius_i / p.reference_radius, 2);
    const double mj = p.mass * std::pow(head_on.radius_j / p.reference_radius, 2);
    const double omega = std::sqrt(p.kn * (mi + mj) / (mi * mj));
    CHECK_NEAR(r.contact_time, M_PI / omega, 2e-4);
    CHECK_NEAR(r.max_overlap, head_on.speed / omega, 1e-4);
    CHECK_NEAR(r.normal_ratio, -1.0, 1e-4);
    // Choque oblicuo: la regla de disco duro reproduce la restitución tangencial del blando.
    CollisionSetup oblique;
    oblique.offset = 0.5;
    oblique.speed = 0.5;
    const CollisionResult s = simulate_collision(p, oblique);
    CHECK_NEAR(s.tangential_ratio, s.hard_tangential_ratio, 0.05 * s.hard_tangential_ratio);
    CHECK_NEAR(s.normal_ratio, -1.0, 0.05);

    // Con fuerza social, a 1,5 m/s no llegan a tocarse: la energía cinética relativa (~40 J)
    // es menor que A B = 160 J, y como la fuerza social es conservativa el rebote es elástico.
    Params q;
    q.dt = 1e-4;
    const CollisionResult u = simulate_collision(q, head_on);
    CHECK(u.max_overlap == 0.0);
    CHECK(u.contact_time == 0.0);
    CHECK_NEAR(u.normal_ratio, -1.0, 1e-4);
    return test::finish("test_collision");
}
