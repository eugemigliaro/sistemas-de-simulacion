#pragma once

#include <cstddef>
#include <random>
#include <vector>

#include "tpf/model.hpp"
#include "tpf/output.hpp"
#include "tpf/sfm.hpp"

namespace tpf {

// Dirección más cercana a `e` sin componente hacia ninguna pared (o marco de la puerta)
// cuyo segmento esté a menos de `visibility` del centro `position` (modelo vicsek). Si
// ninguna dirección cumple con todas, se dejan de contar las más lejanas hasta que alguna
// cumpla. Entre dos igual de cercanas (llegada de frente) elige la más alineada con
// `velocity` y, si empatan, la de la tangente (-n_y, n_x).
[[nodiscard]] Vec2 avoid_walls(const Room& room, const Vec2& position, const Vec2& e, const Vec2& velocity,
                               double visibility);

// Dirección deseada de los agentes que todavía no ven la puerta [B26, pp. 3-4]:
// visibilidad, reflexión de la dirección propia en las paredes y regla de manada.
// Con herd_model = vicsek, la regla es la del grupo (ver Params::herd_model).
class Navigation {
public:
    Navigation(const Params& params, const Room& room);

    // Estado inicial: posiciones de referencia y, con vicsek, la dirección de Vicsek de
    // cada agente (la sorteada) con las paredes que ya ve.
    void start(std::vector<Agent>& agents, const std::vector<std::size_t>& active);

    // Vicsek: en cada paso, la dirección deseada de los que no ven la puerta es la de
    // Vicsek sin acercarse a las paredes que ven (avoid_walls). Devuelve si alguna cambió.
    bool steer(std::vector<Agent>& agents, const std::vector<std::size_t>& active);

    // Marca como que ven la puerta a los que llegaron a menos de d_vis de ella (o la
    // cruzaron) y escribe `seen <t> <id>`. Devuelve si alguno cambió.
    bool update_sight(std::vector<Agent>& agents, const std::vector<std::size_t>& active, double time,
                      Writer& writer) const;

    // Refleja la dirección propia de los que no ven la puerta si su borde está a menos de
    // reflect_gap de una pared (o de un marco de la puerta) y la dirección apunta hacia
    // ella: e <- e - 2 (e . n) n. Devuelve si alguna cambió.
    bool reflect(std::vector<Agent>& agents, const std::vector<std::size_t>& active);

    // Guarda las posiciones de referencia para medir el desplazamiento hasta la próxima
    // revisión (frustración y marcha). La llama el esquema al empezar; herd() la renueva.
    void anchor(const std::vector<Agent>& agents);

    // Regla de manada, sincrónica: con las direcciones deseadas de todos en este instante,
    // cada uno de los que no ven la puerta pasa a e <- Norm[(1 - p) e_propia + p <e_j>], donde
    // <e_j> es la dirección media de los vecinos adentro de la sala a menos de R entre
    // centros (incluidos los que ya ven la puerta, que apuntan hacia ella). Con memoria,
    // e_propia es la e anterior; sin memoria, la sorteada al principio. Sin vecinos, o si la
    // suma se anula, queda e_propia. Con herd_noise > 0, después se gira un ángulo al azar.
    // Variante A (herd_frustration = v_min > 0): el que se desplazó menos que v_min decision_dt
    // desde la revisión anterior, sin haberse reflejado, sortea antes una e_propia nueva.
    // Variante B (herd_motion): <e_j> usa los desplazamientos de los vecinos en lugar de sus
    // direcciones deseadas y, con memoria, e_propia es el versor del desplazamiento propio
    // (la e anterior si se reflejó o si no se movió en absoluto).
    // Con vicsek, la revisión es la del modelo del grupo: dirección de la suma de los
    // versores de las velocidades a menos de d_vis más el ruido; la aplica steer() en el
    // mismo paso.
    void herd(std::vector<Agent>& agents, const std::vector<std::size_t>& active);

private:
    const Params& params_;
    const Room& room_;
    CellGrid grid_;                    // celdas de lado >= R (o d_vis)
    std::vector<std::size_t> inside_;  // los de `active` adentro de la sala
    std::vector<Vec2> direction_;      // lo que los vecinos ven de cada agente en la revisión
    std::vector<Vec2> sum_;            // suma de lo que ve de sus vecinos (sin él)
    std::vector<int> count_;           // cuántos vecinos tiene
    std::vector<Vec2> updated_;
    std::vector<Vec2> anchor_;      // posición en la revisión anterior
    std::vector<char> reflected_;   // se reflejó desde la revisión anterior
    std::vector<Vec2> vicsek_;      // vicsek: dirección de la última revisión, antes de las paredes
    std::mt19937_64 rng_;

    Vec2 random_direction();
    Vec2 rotate_noise(const Vec2& e);
    // Para los de `active` adentro de la sala que no ven la puerta: sum_ y count_ con lo que
    // ven (direction_) de los demás adentro a menos de `radius` entre centros.
    void gather(const std::vector<Agent>& agents, const std::vector<std::size_t>& active, double radius);
    void herd_vicsek(std::vector<Agent>& agents, const std::vector<std::size_t>& active);
};

}  // namespace tpf
