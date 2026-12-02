"""Resume el test estadístico del dt: por dt, corridas trabadas, caudal específico J/d y t90,
y la diferencia pareada de cada uno contra el dt más chico, con su intervalo del 95 %
(t de Student). Escribe experiments/results/dt.csv.

Uso: python scripts/resumen_dt.py
"""
from __future__ import annotations

import re

from common import RAW, RESULTS, paired_rows, write_rows
from tpfanalysis.io import read_run


def main() -> None:
    runs: dict[float, dict[int, object]] = {}
    for path in sorted((RAW / "dt").glob("dt*_seed*.txt")):
        dt, seed = re.match(r"dt([\d.e-]+)_seed(\d+)", path.stem).groups()
        run = read_run(path)
        if "exited" in run.summary:
            runs.setdefault(float(dt), {})[int(seed)] = run
    reference = min(runs)
    rows = paired_rows(runs, reference, "dt")
    for row in rows:
        versus = (" (referencia)" if row["dt"] == reference else
                  f"; dif. J/d = {row['specific_flow_diff_mean']:+.3f} ± {row['specific_flow_diff_half_ci95']:.3f}"
                  f"; dif. t90 = {row['t90_diff_mean']:+.1f} ± {row['t90_diff_half_ci95']:.1f} s (IC 95 %)")
        print(f"dt = {row['dt'] * 1e3:g} ms: trabadas {row['clogged']}/{row['runs']}; "
              f"J/d = {row['specific_flow_mean']:.3f} ± {row['specific_flow_std']:.3f} p/(m s); "
              f"t90 = {row['t90_mean']:.1f} ± {row['t90_std']:.1f} s ({row['t90_n']} llegan)" + versus)
    write_rows(RESULTS / "dt.csv", rows)


if __name__ == "__main__":
    main()
