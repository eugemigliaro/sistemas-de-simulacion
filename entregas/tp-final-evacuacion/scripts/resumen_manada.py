"""Resume el estudio 2. Por corrida guarda las series en el tiempo (agentes adentro, agentes
que todavía no vieron la puerta y polarización local de los que buscan) en
experiments/raw/manada/series/, porque leer los cuadros es lo más lento. Por eta, con la media
y el desvío entre realizaciones:

- corridas, trabadas y cuántas llegan al 90 % de las salidas;
- t90 y tiempo de búsqueda (cuando vio la puerta el 90 %);
- polarización media en el estacionario: desde los 20 s hasta que vio la puerta la mitad;
- caudal específico J/d;
- las diferencias de t90 y de J/d con la misma semilla y visibilidad total (estudio 1,
  A = 1000 N, N = 500), con el intervalo del 95 %.

Escribe experiments/results/manada.csv.
Uso: python scripts/resumen_manada.py
"""
from __future__ import annotations

import math
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from common import RESULTS, write_rows
from run_fuerza_social import path_of_agents
from run_manada import FOLDER, NOISES, SEEDS, path_of
from tpfanalysis.io import read_run
from tpfanalysis.observables import local_polarization, population, search_time, specific_flow, t90, unseen
from tpfanalysis.stats import mean_ci95, mean_std

SERIES = FOLDER / "series"
TRANSIENT = 20.0      # s: la polarización tarda unos 20 s (40 revisiones) en estabilizarse
SEEN_FRACTION = 0.5   # el estacionario termina cuando vio la puerta esta fracción


def series_path(noise: float, seed: int):
    return SERIES / f"eta{noise:g}_seed{seed}.npz"


def series(job: tuple[float, int]):
    """Guarda los instantes de los cuadros, los agentes adentro, los que buscan y la
    polarización local; se leen con np.load(series_path(eta, seed))."""
    noise, seed = job
    target = series_path(noise, seed)
    if not target.exists():
        path = path_of(noise, seed)
        run = read_run(path)
        times, phi, counted = local_polarization(path, run)
        SERIES.mkdir(parents=True, exist_ok=True)
        partial = target.with_name(target.stem + ".partial.npz")
        np.savez(partial, time=times, phi=phi, counted=counted, inside=population(run, times),
                 searching=unseen(run, times))
        partial.rename(target)


def stationary_polarization(noise: float, seed: int, agents: int) -> float:
    """Media de la polarización local desde TRANSIENT hasta que vio la puerta SEEN_FRACTION."""
    data = np.load(series_path(noise, seed))
    time, phi, searching = data["time"], data["phi"], data["searching"]
    seen = searching <= (1 - SEEN_FRACTION) * agents
    end = time[np.argmax(seen)] if seen.any() else time[-1]
    window = (time >= TRANSIENT) & (time <= end)
    return float(np.nanmean(phi[window])) if np.isfinite(phi[window]).any() else float("nan")


def main() -> None:
    jobs = [(eta, s) for eta in NOISES for s in SEEDS]
    with ProcessPoolExecutor(int(os.environ.get("TPF_WORKERS", "7"))) as pool:
        list(pool.map(series, jobs))

    reference = {s: read_run(path_of_agents(500, s)) for s in SEEDS}
    rows = []
    print(f"{'eta':>5} | trab. | 90 % | polarización  | búsqueda 90 % (s) | t90 (s)       "
          f"| t90 − vis. total (s) | J/d         | J/d − vis. total")
    for eta in NOISES:
        runs = {s: read_run(path_of(eta, s)) for s in SEEDS}
        row = {"eta": eta, "runs": len(runs), "clogged": sum(int(r.summary["clogged"]) for r in runs.values()),
               "reached90": sum(math.isfinite(t90(r)) for r in runs.values())}
        observables = {"t90": t90, "search90": lambda r: search_time(r, 0.9), "specific_flow": specific_flow}
        for label, observable in observables.items():
            mean, std, n = mean_std(observable(r) for r in runs.values())
            row.update({f"{label}_mean": mean, f"{label}_std": std, f"{label}_n": n})
        mean, std, n = mean_std(stationary_polarization(eta, s, runs[s].agents) for s in SEEDS)
        row.update({"polarization_mean": mean, "polarization_std": std, "polarization_n": n})
        for label, observable in (("t90", t90), ("specific_flow", specific_flow)):
            diff, half, _ = mean_ci95(observable(runs[s]) - observable(reference[s]) for s in SEEDS)
            row.update({f"{label}_diff_mean": diff, f"{label}_diff_half_ci95": half})
        rows.append(row)
        print(f"{eta:5.2f} | {row['clogged']:>5} | {row['reached90']:>4} "
              f"| {row['polarization_mean']:.3f} ± {row['polarization_std']:.3f} "
              f"| {row['search90_mean']:6.0f} ± {row['search90_std']:<8.0f} "
              f"| {row['t90_mean']:6.0f} ± {row['t90_std']:<5.0f} "
              f"| {row['t90_diff_mean']:+6.0f} ± {row['t90_diff_half_ci95']:<11.0f} "
              f"| {row['specific_flow_mean']:.2f} ± {row['specific_flow_std']:.2f} "
              f"| {row['specific_flow_diff_mean']:+.2f} ± {row['specific_flow_diff_half_ci95']:.2f}")
    write_rows(RESULTS / "manada.csv", rows)


if __name__ == "__main__":
    main()
