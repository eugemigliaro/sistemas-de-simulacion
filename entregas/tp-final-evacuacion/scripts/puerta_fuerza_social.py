"""Estudio 1, barrido de N: qué pasa frente a la puerta. Corre de nuevo, con cuadros cada
0,5 s, las corridas del barrido de N (A = 1000 N, mismas semillas y opciones, así que las
salidas son las mismas) para algunos N. En cada cuadro entre el 10 % y el 90 % de las salidas
mide, para los agentes adentro a menos de R del centro de la puerta:

- cuántos hay, y en qué fracción de los cuadros hay menos de 4 (si es 0, la puerta está
  saturada: siempre hay cola);
- qué fracción toca a otro agente, y la mediana del hueco al vecino más cercano;
- la mediana de su rapidez.

Escribe experiments/results/fuerza-social-puerta.csv (medias entre semillas).
Uso: python scripts/puerta_fuerza_social.py
"""
from __future__ import annotations

import numpy as np

from common import DT, RAW, RESULTS, evacuate, run_all, write_rows
from run_fuerza_social import CHOSEN_FORCE, SEEDS
from tpfanalysis.io import iter_frames, read_run
from tpfanalysis.observables import exit_times

AGENTS = (100, 200, 300, 500, 1000)
RADIUS = 2.0
OUTPUT_DT = 0.5
FOLDER = RAW / "fuerza-social" / "puerta"


def path_of(agents: int, seed: int):
    return FOLDER / f"N{agents}_seed{seed}.txt"


def measure(path) -> dict:
    run = read_run(path)
    t = exit_times(run)
    n = run.agents
    t10, t90 = t[int(np.floor(0.1 * (n - 1)))], t[min(int(np.ceil(0.9 * (n - 1))), len(t) - 1)]
    door = np.array([float(run.params["side"]) / 2, 0.0])
    counts, touching, gaps, speeds = [], [], [], []
    for frame in iter_frames(path):
        if not t10 <= frame.time <= t90:
            continue
        inside = frame.position[:, 1] > 0
        position, radius = frame.position[inside], run.radius[frame.ids[inside]]
        near = np.linalg.norm(position - door, axis=1) < RADIUS
        gap = np.linalg.norm(position[:, None] - position[None], axis=2) - (radius[:, None] + radius[None])
        np.fill_diagonal(gap, np.inf)
        counts.append(int(near.sum()))
        if not near.any():
            continue
        nearest = gap[near].min(axis=1)
        touching.append(float(np.mean(nearest < 0)))
        gaps.extend(nearest)
        speeds.extend(np.linalg.norm(frame.velocity[inside][near], axis=1))
    counts = np.array(counts)
    return {"near_median": float(np.median(counts)), "near_min": int(np.min(counts)),
            "unsaturated": float(np.mean(counts < 4)),
            "touching": float(np.mean(touching)), "gap_median": float(np.median(gaps)),
            "speed_median": float(np.median(speeds))}


def main() -> None:
    jobs = [(path_of(n, s), evacuate(path_of(n, s), scheme="tsdmd", agents=n, social_a=CHOSEN_FORCE, dt=DT,
                                     seed=s, output_dt=OUTPUT_DT))
            for n in AGENTS for s in SEEDS]
    run_all(jobs)
    rows = []
    print(f"Agentes adentro a menos de {RADIUS:g} m del centro de la puerta, entre el 10 % y el 90 % de las salidas")
    for n in AGENTS:
        values = [measure(path_of(n, s)) for s in SEEDS]
        row = {"N": n, **{k: float(np.mean([v[k] for v in values])) for k in values[0]}}
        row["near_min"] = min(v["near_min"] for v in values)
        rows.append(row)
        print(f"N = {n:4d}: hay {row['near_median']:.0f} (mínimo {row['near_min']}); tocan a otro "
              f"{row['touching']:.0%}; hueco mediano {row['gap_median'] * 100:+.1f} cm; "
              f"rapidez mediana {row['speed_median']:.2f} m/s")
    write_rows(RESULTS / "fuerza-social-puerta.csv", rows)


if __name__ == "__main__":
    main()
