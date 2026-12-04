"""Resume el estudio 3. Por corrida guarda las series en el tiempo (agentes adentro y agentes
que todavía no vieron la puerta, cada 1 s) en experiments/raw/visibilidad/series/, porque leer
las salidas con cuadros es lento. Por (eta, d_vis), con la media y el desvío entre
realizaciones:

- corridas, trabadas y cuántas llegan al 90 % de las salidas;
- tiempo de búsqueda (cuando vio la puerta el 90 %) y t90, los dos observables acordados;
- caudal específico J/d, para ver si la puerta está saturada;
- espera media: para cada agente que salió, el tiempo desde que vio la puerta hasta que salió
  (cola y paso), promediado sobre los agentes;
- la diferencia de t90 con la misma semilla y d_vis = 56 m (todos ven la puerta desde el
  principio), con el intervalo del 95 %.

Escribe experiments/results/visibilidad.csv.
Uso: python scripts/resumen_visibilidad.py
"""
from __future__ import annotations

import math
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from common import RESULTS, write_rows
from run_visibilidad import FOLDER, NOISES, REFERENCE, SEEDS, VISIBILITIES, path_of
from tpfanalysis.io import read_run
from tpfanalysis.observables import population, search_time, specific_flow, t90, unseen
from tpfanalysis.stats import mean_ci95, mean_std

SERIES = FOLDER / "series"


def series_path(visibility: float, noise: float, seed: int):
    return SERIES / f"dvis{visibility:g}_eta{noise:g}_seed{seed}.npz"


def mean_wait(run) -> float:
    """Promedio, sobre los agentes que salieron, del tiempo entre que vieron la puerta y salieron."""
    seen = {int(i): t for t, i in run.seen}
    waits = [t - seen[int(i)] for t, i in run.exits if int(i) in seen]
    return float(np.mean(waits)) if waits else float("nan")


def summarize_run(job: tuple[float, float, int]) -> dict:
    """Observables de una corrida; de paso guarda sus series (se leen con np.load)."""
    visibility, noise, seed = job
    run = read_run(path_of(visibility, noise, seed))
    target = series_path(visibility, noise, seed)
    if not target.exists():
        times = np.arange(0.0, float(run.summary["end_time"]) + 1.0, 1.0)
        SERIES.mkdir(parents=True, exist_ok=True)
        partial = target.with_name(target.stem + ".partial.npz")
        np.savez(partial, time=times, inside=population(run, times), searching=unseen(run, times))
        partial.rename(target)
    return {"clogged": int(run.summary["clogged"]), "t90": t90(run), "search90": search_time(run, 0.9),
            "specific_flow": specific_flow(run), "wait": mean_wait(run)}


def main() -> None:
    jobs = [(d, eta, s) for eta in NOISES for d in VISIBILITIES for s in SEEDS]
    with ProcessPoolExecutor(int(os.environ.get("TPF_WORKERS", "7"))) as pool:
        values = dict(zip(jobs, pool.map(summarize_run, jobs)))

    rows = []
    print(f"{'eta':>4} {'d_vis':>5} | trab. | 90 % | búsqueda 90 % (s) | t90 (s)         | t90 − d_vis 56 m (s) "
          f"| J/d         | espera (s)")
    for eta in NOISES:
        for d in VISIBILITIES:
            runs = {s: values[(d, eta, s)] for s in SEEDS}
            row = {"eta": eta, "visibility": d, "runs": len(runs),
                   "clogged": sum(r["clogged"] for r in runs.values()),
                   "reached90": sum(math.isfinite(r["t90"]) for r in runs.values())}
            for label in ("search90", "t90", "specific_flow", "wait"):
                mean, std, n = mean_std(r[label] for r in runs.values())
                row.update({f"{label}_mean": mean, f"{label}_std": std, f"{label}_n": n})
            diff, half, _ = mean_ci95(runs[s]["t90"] - values[(REFERENCE, eta, s)]["t90"] for s in SEEDS)
            row.update({"t90_diff_mean": diff, "t90_diff_half_ci95": half})
            rows.append(row)
            print(f"{eta:4.2f} {d:5g} | {row['clogged']:>5} | {row['reached90']:>4} "
                  f"| {row['search90_mean']:6.0f} ± {row['search90_std']:<8.0f} "
                  f"| {row['t90_mean']:6.0f} ± {row['t90_std']:<7.0f} "
                  f"| {diff:+6.0f} ± {half:<12.0f} "
                  f"| {row['specific_flow_mean']:.2f} ± {row['specific_flow_std']:.2f} "
                  f"| {row['wait_mean']:5.0f} ± {row['wait_std']:.0f}")
    write_rows(RESULTS / "visibilidad.csv", rows)


if __name__ == "__main__":
    main()
