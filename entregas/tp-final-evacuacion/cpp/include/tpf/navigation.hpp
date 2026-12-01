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
    bool reflect(std::vector<Agent>& agents, const std::vector<std::size_t>& active) const;

    // Regla de manada, sincrónica: con las direcciones deseadas de todos en este instante,
    // cada uno de los que no ven la puerta pasa a e <- Norm[(1 - p) e_propia + p <e_j>], donde
    // <e_j> es la dirección media de los vecinos adentro de la sala a menos de R entre
    // centros (incluidos los que ya ven la puerta, que apuntan hacia ella). Con memoria,
    // e_propia es la e anterior; sin memoria, la sorteada al principio. Sin vecinos, o si la
    // suma se anula, queda e_propia. Con herd_noise > 0, después se gira un ángulo al azar.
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
    std::mt19937_64 rng_;
};

}  // namespace tpf
