#pragma once

#include <cstddef>
#include <random>
#include <vector>

#include "tpf/model.hpp"
#include "tpf/output.hpp"

namespace tpf {

// Dirección deseada de los agentes que todavía no ven la puerta [B26, pp. 3-4]:
// visibilidad, reflexión de la dirección propia en las paredes y regla de manada.
class Navigation {
public:
    Navigation(const Params& params, const Room& room);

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
    void herd(std::vector<Agent>& agents, const std::vector<std::size_t>& active);

private:
    const Params& params_;
    const Room& room_;
    double cell_size_;
    int cells_;
    std::vector<int> head_;
    std::vector<int> next_;
    std::vector<Vec2> direction_;  // dirección deseada de cada agente en el instante de la revisión
    std::vector<Vec2> updated_;
    std::vector<Vec2> anchor_;      // posición en la revisión anterior
    std::vector<char> reflected_;   // se reflejó desde la revisión anterior
    std::mt19937_64 rng_;

    Vec2 random_direction();
};

}  // namespace tpf
