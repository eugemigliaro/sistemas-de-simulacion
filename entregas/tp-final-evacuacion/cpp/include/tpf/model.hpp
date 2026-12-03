#pragma once

#include <array>
#include <cstdint>
#include <limits>
#include <string_view>
#include <vector>

#include "tpf/vec2.hpp"

namespace tpf {

enum class Scheme { TimeStep, EventDriven, Hybrid };

// Segundo target, una vez cruzada la línea de la puerta: alejarse de la puerta
// lo más rápido posible (-y debajo de ella) o ir a un punto común (L/2, -D).
enum class SecondTarget { Away, Point };

// Recuperación de v_d en EDMD puro: patadas cada delta o relajación analítica.
enum class Relaxation { Kicks, Analytic };

// Regla de los agentes que no ven la puerta: la de Helbing [B26, ec. 4], con p, o el
// modelo del grupo (02/12), un Vicsek con velocidades y paredes (ver Params::herd_model).
enum class HerdModel { Helbing, Vicsek };

[[nodiscard]] Scheme parse_scheme(std::string_view name);
[[nodiscard]] std::string_view to_string(Scheme scheme) noexcept;
[[nodiscard]] SecondTarget parse_second_target(std::string_view name);
[[nodiscard]] std::string_view to_string(SecondTarget target) noexcept;
[[nodiscard]] Relaxation parse_relaxation(std::string_view name);
[[nodiscard]] std::string_view to_string(Relaxation relaxation) noexcept;
[[nodiscard]] HerdModel parse_herd_model(std::string_view name);
[[nodiscard]] std::string_view to_string(HerdModel model) noexcept;

struct Params {
    // Sistema [TP05, p. 3].
    int agents = 500;
    double side = 50.0;          // L [m]
    double door = 0.8;           // d [m]
    double radius_min = 0.18;    // radios uniformes en [radius_min, radius_max] [m]
    double radius_max = 0.25;
    double desired_speed = 1.5;  // v_d [m/s]
    double exit_distance = 1.0;  // se retiran a esta distancia de la puerta [m]
    double target_fraction = 0.6;  // fracción central de la puerta a la que apuntan [B28, p. 4]
    SecondTarget second_target = SecondTarget::Away;
    double second_target_distance = 5.0;  // D del target común (L/2, -D) [m]

    // SFM sin fuerza social [B26, p. 2].
    double mass = 80.0;          // m [kg] para reference_radius
    bool mass_by_area = true;    // m_i = mass (r_i / reference_radius)^2; si no, mass para todos
    double reference_radius = 0.215;
    double tau = 0.5;            // tiempo de relajación [s]
    double kn = 1.2e5;           // k, rigidez normal [N/m]
    double kt = 2.4e5;           // kappa, fricción deslizante [kg/(m s)]
    // Fluctuación opcional (no está en el paper; ver docs): fuerza aleatoria gaussiana solo
    // sobre agentes en contacto, de desvío noise * m v_d / tau por componente, renovada cada noise_time.
    double noise = 0.0;
    double noise_time = 0.1;     // [s]

    // Fuerza social del SFM completo [B26, pp. 1-2]: A exp((r_ij - d_ij)/B) n_ij entre agentes
    // y A exp((r_i - d_iW)/B) n_iW con las paredes. Con social_a = 0 es el SFM del TP5.
    double social_a = 2000.0;    // A [N]
    double social_b = 0.08;      // B [m]
    double social_cutoff = 1.0;  // se ignora si la separación entre bordes supera esto [m]

    // Visibilidad y manada [B26, pp. 3-4]. Un agente ve la puerta cuando su centro está a menos
    // de `visibility` del segmento de la puerta y desde entonces la recuerda. El que no la ve
    // camina según su dirección propia, que cada decision_dt se mezcla con la de sus vecinos:
    // e <- Norm[(1 - p) e + p <e_j>], con memoria (ec. 4 de B26), y se refleja en las paredes.
    double visibility = std::numeric_limits<double>::infinity();  // d_vis [m]
    double panic = 0.0;          // p
    double herd_radius = 5.0;    // R: vecinos a menos de esta distancia entre centros [m]
    double decision_dt = 0.5;    // intervalo entre revisiones de la dirección propia [s]
    double reflect_gap = 0.5;    // refleja la dirección propia si su borde está a menos de esto de una pared [m]
    bool herd_memory = true;     // con memoria, la dirección propia es la deseada de la revisión anterior;
                                 // sin memoria, es la sorteada al principio (solo cambia al reflejarse)
    double herd_noise = 0.0;     // eta en [0, 1], escala del TP2: cada revisión gira la dirección un ángulo
                                 // uniforme en [-eta pi, eta pi] (eta = 1: dirección al azar)
    // Frustración (variante A, inferencia del grupo): en cada revisión, el que no ve la puerta y
    // avanzó en promedio menos que esto desde la revisión anterior sortea una dirección propia
    // nueva, como al principio. No cuenta el que se reflejó en ese intervalo. 0: apagada [m/s].
    double herd_frustration = 0.0;
    // Marcha (variante B, inferencia del grupo): <e_j> es el versor de la suma de los
    // desplazamientos de los vecinos desde la revisión anterior (pesa más el que se mueve) y,
    // con memoria, la dirección propia es la del desplazamiento propio en ese intervalo.
    bool herd_motion = false;
    // Modelo de los que no ven la puerta. Helbing: lo de arriba. Vicsek (modelo del grupo,
    // 02/12): cada decision_dt, la dirección de la suma de los versores de las velocidades
    // de los agentes adentro a menos de `visibility` (él incluido, también los que ven la
    // puerta; todos pesan uno) girada un ángulo uniforme en [-herd_noise pi, herd_noise pi];
    // si la suma se anula, queda la anterior.
    // En cada paso, la deseada es la dirección más cercana a esa que no tiene componente
    // hacia ninguna pared a menos de `visibility`; si no hay ninguna, se dejan de contar las
    // paredes más lejanas hasta que la haya. Ignora panic, herd_radius y reflect_gap.
    HerdModel herd_model = HerdModel::Helbing;

    // Esquema.
    Scheme scheme = Scheme::TimeStep;
    double dt = 1e-3;            // paso de TSDMD y reloj del híbrido [s]
    double t_star = 0.5;         // híbrido: pasa a TSDMD T* antes de un contacto posible [s]
    double t_out_factor = 2.0;   // híbrido: vuelve a EDMD si no hay contacto posible en t_out_factor T*
    double speed_bound = 3.0;    // híbrido: cota V_max de la rapidez de los agentes TSDMD [m/s]
    int relax_check_every = 10;  // híbrido: cada cuántos pasos se buscan agentes TSDMD que puedan volver a EDMD
    Relaxation relaxation = Relaxation::Kicks;
    double kick = 0.05;          // EDMD: intervalo delta entre patadas de relajación [s]
    double aim_tolerance = 0.01;  // EDMD analítico: reapunta si la dirección al target cambia más que esto [rad]
    double relax_tolerance = 0.01;  // relajado si |v - v_d e| <= tol v_d
    double core_reduction = 0.0;  // EDMD puro: choca a distancia r_i + r_j - core_reduction (núcleo duro reducido) [m]

    // Configuración de la corrida (no cambia la dinámica).
    double t_max = 4000.0;       // corte de seguridad [s]
    double clog_time = 300.0;    // atasco: si no sale nadie durante este tiempo, la corrida termina [s]
    double output_dt = 0.0;      // cada cuánto se escribe el estado; 0: no se escriben cuadros
    double progress = 0.0;       // cada cuánto tiempo simulado se informa el avance por stderr; 0: nunca
    std::uint64_t seed = 0;
};

void validate(const Params& params);

struct Segment {
    Vec2 a;
    Vec2 b;
};

// Sala [0, L] x [0, L] con una puerta de ancho d centrada en la pared y = 0.
struct Room {
    explicit Room(const Params& params);

    double side;
    double door_left;
    double door_right;
    double target_left;
    double target_right;
    double exit_distance;
    SecondTarget second_target;
    Vec2 second_point;
    Segment door;
    std::array<Segment, 5> walls;

    // Dirección deseada. Adentro: hacia el punto del tramo central de la puerta más
    // cercano. Afuera (segundo target): alejándose de la puerta por el camino más
    // corto (-y debajo de ella) o hacia el punto común (L/2, -D).
    [[nodiscard]] Vec2 desired_direction(const Vec2& position, bool outside) const noexcept;

    // Distancia del centro al segmento de la puerta; se retira al llegar a exit_distance.
    [[nodiscard]] double door_distance(const Vec2& position) const noexcept;
};

[[nodiscard]] Vec2 closest_point(const Segment& segment, const Vec2& point) noexcept;

// Modo de cada agente en el híbrido; en los esquemas puros es fijo.
enum class Mode : std::uint8_t { TimeStep = 0, EventDriven = 1 };

struct Agent {
    Vec2 position;       // en EDMD, posición en el instante `since`
    Vec2 velocity;
    Vec2 acceleration;   // a(t_n), para Beeman
    Vec2 previous_acceleration;  // a(t_n - dt)
    double radius = 0.0;
    double mass = 0.0;
    double since = 0.0;  // instante de referencia de la trayectoria recta (EDMD)
    std::uint32_t version = 0;  // cambia cada vez que cambia la trayectoria: invalida eventos
    bool outside = false;  // ya cruzó la puerta: usa el segundo target
    bool active = true;
    bool relaxed = true;   // EDMD: v = v_d e, sin patadas pendientes
    bool sees_door = true; // ya vio la puerta (o la cruzó): camina hacia ella
    Vec2 heading{0.0, -1.0};  // dirección deseada mientras no ve la puerta (versor)
    Vec2 own{0.0, -1.0};      // dirección propia sorteada al principio (sin memoria; con memoria = heading)
    Mode mode = Mode::TimeStep;

    [[nodiscard]] Vec2 position_at(double time) const noexcept {
        return position + (time - since) * velocity;
    }
};

// Dirección deseada de un agente: hacia la puerta (o el segundo target) si ya la vio,
// y si no, su dirección propia.
[[nodiscard]] inline Vec2 desired_direction(const Room& room, const Agent& agent) noexcept {
    return agent.sees_door || agent.outside ? room.desired_direction(agent.position, agent.outside) : agent.heading;
}

}  // namespace tpf
