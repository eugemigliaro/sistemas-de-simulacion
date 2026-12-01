#pragma once

#include <vector>

#include "tpf/model.hpp"

namespace tpf {

// Radios uniformes en [radius_min, radius_max] y posiciones uniformes en la sala,
// sin superposición con otros agentes ni con las paredes [TP05, p. 3]. Cada uno tiene
// una dirección propia al azar; los que ven la puerta arrancan caminando hacia ella y
// los demás en su dirección propia, con v = v_d e, ya relajados.
[[nodiscard]] std::vector<Agent> initial_agents(const Params& params, const Room& room);

}  // namespace tpf
