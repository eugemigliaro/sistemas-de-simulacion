"""Estudio 2: qué pasa frente a la puerta con poco ruido, comparado con visibilidad total.
Con las mismas medidas de puerta_fuerza_social.py (agentes adentro a menos de 2 m del centro
de la puerta, entre el 10 % y el 90 % de las salidas): cuántos hay, qué fracción toca a otro,
el hueco mediano al vecino más cercano y la rapidez mediana. La referencia son las corridas
con visibilidad total y las mismas semillas (puerta_fuerza_social.py, N = 500). Escribe
experiments/results/manada-puerta.csv (medias entre semillas, y la diferencia pareada de la
fracción que toca a otro, con el intervalo del 95 %).

Uso: python scripts/puerta_manada.py (después de run_manada.py y puerta_fuerza_social.py)
"""
from __future__ import annotations

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from common import RESULTS, write_rows
from puerta_fuerza_social import measure, path_of as reference_path
from run_manada import SEEDS, path_of
from tpfanalysis.stats import mean_ci95

NOISES = (0.0, 0.1, 0.2, 0.25, 0.3, 0.35, 0.4, 0.5)


def job(item):
    kind, noise, seed = item
    return item, measure(reference_path(500, seed) if kind == "total" else path_of(noise, seed))


def main() -> None:
    items = [("total", None, s) for s in SEEDS] + [("eta", eta, s) for eta in NOISES for s in SEEDS]
    with ProcessPoolExecutor(int(os.environ.get("TPF_WORKERS", "7"))) as pool:
        results = dict(pool.map(job, items))
    reference = {s: results[("total", None, s)] for s in SEEDS}
    groups = [("visibilidad total", None, reference)] + [
        (f"eta = {eta:g}", eta, {s: results[("eta", eta, s)] for s in SEEDS}) for eta in NOISES]
    rows = []
    print("Agentes adentro a menos de 2 m del centro de la puerta, entre el 10 % y el 90 % de las salidas")
    for name, eta, group in groups:
        row = {"case": name, "eta": eta, **{k: float(np.mean([v[k] for v in group.values()]))
                                            for k in ("near_median", "unsaturated", "touching", "gap_median", "speed_median")}}
        diff, half, _ = mean_ci95(group[s]["touching"] - reference[s]["touching"] for s in SEEDS)
        row.update({"touching_diff_mean": diff if eta is not None else 0.0,
                    "touching_diff_half_ci95": half if eta is not None else float("nan")})
        rows.append(row)
        versus = "" if eta is None else f" (dif. {diff:+.0%} ± {half:.0%})"
        print(f"{name:>17}: hay {row['near_median']:.0f} (menos de 4 en el {row['unsaturated']:.0%} de los cuadros); "
              f"tocan a otro {row['touching']:.0%}{versus}; "
              f"hueco mediano {row['gap_median'] * 100:+.1f} cm; rapidez mediana {row['speed_median']:.2f} m/s")
    write_rows(RESULTS / "manada-puerta.csv", rows)


if __name__ == "__main__":
    main()
