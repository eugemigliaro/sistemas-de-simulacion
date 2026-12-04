"""Piloto del estudio 3 (visibilidad), antes de fijar su diseño: cuánto tardan la búsqueda y
la evacuación en los extremos del barrido de d_vis, con poco ruido (eta = 0) y con el ruido
en el que la búsqueda empieza a limitar en el estudio 2 (eta = 0,5).

TSDMD, N = 500, A = 1000 N (estudio 1), modelo de Vicsek con versores y paredes, dt = 2 ms,
semillas 301 y 302 (las de los estudios 1 y 2), t_max = 10 000 s y sin cuadros.
Escribe en experiments/raw/visibilidad/piloto y resume, por (d_vis, eta) y semilla: salidas,
t90, búsqueda (cuando vio la puerta el 90 %), corrida trabada y tiempo de reloj.

Uso: python scripts/piloto_visibilidad.py
"""
from __future__ import annotations

import math

from common import DT, RAW, evacuate, run_all
from run_fuerza_social import CHOSEN_FORCE
from tpfanalysis.io import read_run
from tpfanalysis.observables import search_time, t90

VISIBILITIES = (1.0, 2.0, 4.0, 20.0, 35.0)
NOISES = (0.0, 0.5)
SEEDS = (301, 302)
T_MAX = 10_000.0
FOLDER = RAW / "visibilidad" / "piloto"


def path_of(visibility: float, noise: float, seed: int):
    return FOLDER / f"dvis{visibility:g}_eta{noise:g}_seed{seed}.txt"


def fmt(value: float) -> str:
    return "—" if not math.isfinite(value) else f"{value:.0f}"


def main() -> None:
    jobs = [(path_of(d, eta, s), evacuate(path_of(d, eta, s), scheme="tsdmd", agents=500, social_a=CHOSEN_FORCE,
                                          visibility=d, herd_model="vicsek", herd_noise=eta, dt=DT, seed=s,
                                          t_max=T_MAX))
            for d in VISIBILITIES for eta in NOISES for s in SEEDS]
    # Las de d_vis chico y más ruido son las más largas: primero.
    run_all(sorted(jobs, key=lambda job: (float(job[1][job[1].index("--visibility") + 1]),
                                          -float(job[1][job[1].index("--herd-noise") + 1]))))
    print("d_vis eta semilla | salen  t90  búsqueda90  trabada  reloj(s)")
    for d in VISIBILITIES:
        for eta in NOISES:
            for s in SEEDS:
                run = read_run(path_of(d, eta, s))
                summary = run.summary
                print(f"{d:5g} {eta:3g} {s} | {int(summary['exited']):4d} {fmt(t90(run)):>5} {fmt(search_time(run)):>8}"
                      f"  {int(summary.get('clogged', 0))}  {summary.get('wall_seconds', float('nan')):.0f}")


if __name__ == "__main__":
    main()
