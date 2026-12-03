"""Resume el estudio 1. Para cada punto de los dos barridos: corridas, trabadas, cuántas llegan
al 90 % de las salidas y, sobre esas, el caudal J (personas/s), el caudal específico J/d y el
t90, con la media y el desvío entre realizaciones.

- Barrido de A: elige el A de J/d dentro del rango experimental [T06, p. 22] más cercano a
  su centro. Escribe experiments/results/fuerza-social-a.csv.
- Barrido de N: escribe experiments/results/fuerza-social-n.csv.

Uso: python scripts/resumen_fuerza_social.py
"""
from __future__ import annotations

import math

from common import RESULTS, write_rows
from run_fuerza_social import AGENTS, CHOSEN_FORCE, FORCES, SEEDS, path_of, path_of_agents
from tpfanalysis.io import read_run
from tpfanalysis.observables import flow, specific_flow, t90
from tpfanalysis.stats import mean_std

EXPERIMENTAL = (1.25, 2.0)  # caudal específico experimental, p/(m s) [T06, p. 22]


def summarize(name: str, value: float, paths) -> dict:
    runs = [read_run(p) for p in paths]
    reached = [r for r in runs if math.isfinite(t90(r))]
    row = {name: value, "runs": len(runs), "clogged": sum(int(r.summary["clogged"]) for r in runs),
           "reached90": len(reached)}
    for label, observable in (("flow", flow), ("specific_flow", specific_flow), ("t90", t90)):
        mean, std, _ = mean_std(observable(r) for r in reached)
        row.update({f"{label}_mean": mean, f"{label}_std": std})
    return row


def line(row: dict, name: str, unit: str) -> str:
    return (f"{name} = {row[name]:6g}{unit}: trabadas {row['clogged']}/{row['runs']}, llegan al 90 % "
            f"{row['reached90']}; J = {row['flow_mean']:.2f} ± {row['flow_std']:.2f} personas/s; "
            f"J/d = {row['specific_flow_mean']:.2f} ± {row['specific_flow_std']:.2f} p/(m s); "
            f"t90 = {row['t90_mean']:.0f} ± {row['t90_std']:.0f} s")


def main() -> None:
    low, high = EXPERIMENTAL
    door = float(read_run(path_of(FORCES[0], SEEDS[0])).params["door"])
    print(f"Rango experimental: J/d de {low} a {high} p/(m s), o sea J de {low * door:.2f} a "
          f"{high * door:.2f} personas/s por la puerta de {door:g} m")

    rows = [summarize("A", a, [path_of(a, s) for s in SEEDS]) for a in FORCES]
    inside = [row for row in rows if low <= row["specific_flow_mean"] <= high]
    chosen = min(inside, key=lambda row: abs(row["specific_flow_mean"] - (low + high) / 2), default=None)
    print("\nBarrido de A (N = 500)")
    for row in rows:
        mark = "  <- elegido" if row is chosen else ("  (en el rango)" if row in inside else "")
        print(line(row, "A", " N") + mark)
    write_rows(RESULTS / "fuerza-social-a.csv", rows)

    rows = [summarize("N", n, [path_of_agents(n, s) for s in SEEDS]) for n in AGENTS]
    if chosen is None or chosen["A"] != CHOSEN_FORCE:
        print(f"\nOJO: el barrido de N usa A = {CHOSEN_FORCE:g} N, que no es el elegido.")
    print(f"\nBarrido de N (A = {CHOSEN_FORCE:g} N)")
    for row in rows:
        inside_range = low <= row["specific_flow_mean"] <= high
        print(line(row, "N", "") + ("" if inside_range else "  (fuera del rango)"))
    write_rows(RESULTS / "fuerza-social-n.csv", rows)


if __name__ == "__main__":
    main()
