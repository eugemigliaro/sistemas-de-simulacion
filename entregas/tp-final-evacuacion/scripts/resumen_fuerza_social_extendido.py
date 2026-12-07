"""Resume el barrido extendido de A junto con el del estudio 1 (N = 500, visibilidad total):
para cada A, corridas, trabadas, cuántas llegan al 90 % de las salidas y, sobre esas, J/d y t90
(media y desvío entre realizaciones). El óptimo es el A de mayor J/d medio. Para cada A, la
diferencia de J/d con el óptimo, con la misma semilla e intervalo del 95 %, dice qué A no se
distinguen de él.

Escribe experiments/results/fuerza-social-a-extendido.csv.
Uso: python scripts/resumen_fuerza_social_extendido.py
"""
from __future__ import annotations

import math

from common import RESULTS, write_rows
from resumen_fuerza_social import summarize
from run_fuerza_social import FORCES, SEEDS, path_of
from run_fuerza_social_extendido import EXTENDED_FORCES
from tpfanalysis.io import read_run
from tpfanalysis.observables import specific_flow, t90
from tpfanalysis.stats import mean_ci95


def main() -> None:
    forces = sorted(FORCES + EXTENDED_FORCES)
    rows = [summarize("A", a, [path_of(a, s) for s in SEEDS]) for a in forces]
    best = max(rows, key=lambda row: row["specific_flow_mean"])
    flows = {a: {} for a in forces}
    for a in forces:
        for s in SEEDS:
            run = read_run(path_of(a, s))
            if math.isfinite(t90(run)):
                flows[a][s] = specific_flow(run)
    for row in rows:
        both = [s for s in SEEDS if s in flows[row["A"]] and s in flows[best["A"]]]
        mean, half, n = mean_ci95(flows[row["A"]][s] - flows[best["A"]][s] for s in both)
        row.update({"flow_diff_best_mean": mean, "flow_diff_best_half_ci95": half, "flow_diff_best_n": n})
        same = row is best or abs(mean) <= half
        print(f"A = {row['A']:6g} N: trabadas {row['clogged']:2d}/{row['runs']}, llegan al 90 % {row['reached90']:2d}; "
              f"J/d = {row['specific_flow_mean']:.2f} ± {row['specific_flow_std']:.2f}; "
              f"t90 = {row['t90_mean']:.0f} ± {row['t90_std']:.0f} s; "
              f"J/d − óptimo = {mean:+.2f} ± {half:.2f}" + ("  (no se distingue del óptimo)" if same else ""))
    print(f"\nÓptimo: A = {best['A']:g} N, J/d = {best['specific_flow_mean']:.2f} ± {best['specific_flow_std']:.2f}")
    write_rows(RESULTS / "fuerza-social-a-extendido.csv", rows)


if __name__ == "__main__":
    main()
