"""Resume la validación del corte de la fuerza social: por corte, corridas trabadas, caudal
específico J/d y t90, y la diferencia pareada de cada uno contra el corte más largo, con su
intervalo del 95 % (t de Student). Escribe experiments/results/corte.csv.

Uso: python scripts/resumen_corte.py
"""
from __future__ import annotations

import re

from common import RAW, RESULTS, paired_rows, write_rows
from tpfanalysis.io import read_run


def main() -> None:
    runs: dict[float, dict[int, object]] = {}
    for path in sorted((RAW / "corte").glob("corte*_seed*.txt")):
        cutoff, seed = re.match(r"corte([\d.]+)_seed(\d+)", path.stem).groups()
        run = read_run(path)
        if "exited" in run.summary:
            runs.setdefault(float(cutoff), {})[int(seed)] = run
    reference = max(runs)
    rows = paired_rows(runs, reference, "cutoff")
    for row in rows:
        versus = (" (referencia)" if row["cutoff"] == reference else
                  f"; dif. J/d = {row['specific_flow_diff_mean']:+.3f} ± {row['specific_flow_diff_half_ci95']:.3f}"
                  f"; dif. t90 = {row['t90_diff_mean']:+.1f} ± {row['t90_diff_half_ci95']:.1f} s (IC 95 %)")
        print(f"corte = {row['cutoff']:g} m: trabadas {row['clogged']}/{row['runs']}; "
              f"J/d = {row['specific_flow_mean']:.3f} ± {row['specific_flow_std']:.3f} p/(m s); "
              f"t90 = {row['t90_mean']:.1f} ± {row['t90_std']:.1f} s ({row['t90_n']} llegan)" + versus)
    write_rows(RESULTS / "corte.csv", rows)


if __name__ == "__main__":
    main()
