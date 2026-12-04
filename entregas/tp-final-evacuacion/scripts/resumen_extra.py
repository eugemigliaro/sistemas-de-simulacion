"""Resume el punto extra (run_extra.py). Para cada caso de radios y cada configuración (TSDMD,
EDMD y el híbrido con cada T*), con la media y el desvío entre realizaciones:

- corridas y trabadas;
- tiempo de reloj de las corridas que terminan (la medida principal del punto c del TP5: el de
  la simulación completa);
- costo por segundo simulado, con todas las corridas (la complementaria del TP5: incluye a las
  trabadas);
- tiempo de evacuación (salida del último) de las que terminan, para ver que los esquemas
  resuelven la misma física.

Escribe experiments/results/extra-tiempos.csv.
Uso: python scripts/resumen_extra.py
"""
from __future__ import annotations

from common import RESULTS, write_rows
from run_extra import RADII, SEEDS, configs, path_of
from tpfanalysis.io import read_run
from tpfanalysis.observables import evacuation_time
from tpfanalysis.stats import mean_std


def main() -> None:
    rows = []
    for case in RADII:
        for config in configs():
            runs = [read_run(path_of(case, config, s)) for s in SEEDS if path_of(case, config, s).exists()]
            if not runs:
                continue
            finished = [r for r in runs if r.finished]
            wall = mean_std(float(r.summary["wall_seconds"]) for r in finished)
            cost = mean_std(float(r.summary["wall_seconds"]) / float(r.summary["end_time"]) for r in runs)
            t_evac = mean_std(evacuation_time(r) for r in finished)
            t_star = float(config.rsplit("tstar", 1)[1]) if "tstar" in config else ""
            rows.append({"case": case, "scheme": config.split("_")[0], "t_star": t_star, "runs": len(runs),
                         "clogged": len(runs) - len(finished),
                         "wall_finished_mean": wall[0], "wall_finished_std": wall[1], "finished": wall[2],
                         "cost_per_s_mean": cost[0], "cost_per_s_std": cost[1],
                         "t_evac_mean": t_evac[0], "t_evac_std": t_evac[1]})
            print(f"{case:9s} {config:18s} trabadas {rows[-1]['clogged']:2d}/{len(runs)}; "
                  f"reloj (terminan) = {1e3 * wall[0]:6.1f} ± {1e3 * wall[1]:5.1f} ms; "
                  f"costo = {1e3 * cost[0]:.2f} ± {1e3 * cost[1]:.2f} ms/s; "
                  f"t_evac = {t_evac[0]:.0f} ± {t_evac[1]:.0f} s")
    if not rows:
        raise SystemExit("no hay corridas del punto extra: correr antes scripts/run_extra.py")
    write_rows(RESULTS / "extra-tiempos.csv", rows)


if __name__ == "__main__":
    main()
