#!/usr/bin/env python3
"""Corridas dedicadas a las animaciones de la presentación: las mismas configuraciones de
los estudios, pero con cuadros cada 0,5 s y cortadas temprano, porque las de los estudios o
no tienen cuadros (estudio 1) o duran demasiado para animarlas enteras.

A 30 cuadros por segundo, 0,5 s simulados por cuadro son 15 veces el tiempo real.

Uso: python scripts/run_animaciones.py
"""
from common import DT, RAW, evacuate, run_all
from run_fuerza_social import CHOSEN_FORCE

FOLDER = RAW / "animaciones"
OUTPUT_DT = 0.5
SEED = 301

# nombre: (opciones del motor, hasta cuándo simular). Tres por estudio: los dos extremos del
# barrido y el valor intermedio que se usa en el resto del trabajo.
RUNS = {
    "a0": (dict(social_a=0.0), 600.0),
    "a1000": (dict(social_a=CHOSEN_FORCE), 400.0),
    "a2000": (dict(social_a=2000.0), 260.0),
    "eta0": (dict(social_a=CHOSEN_FORCE, visibility=7.0, herd_model="vicsek", herd_noise=0.0), 400.0),
    "eta04": (dict(social_a=CHOSEN_FORCE, visibility=7.0, herd_model="vicsek", herd_noise=0.4), 600.0),
    "eta1": (dict(social_a=CHOSEN_FORCE, visibility=7.0, herd_model="vicsek", herd_noise=1.0), 600.0),
    "dvis1": (dict(social_a=CHOSEN_FORCE, visibility=1.0, herd_model="vicsek", herd_noise=0.0), 600.0),
    "dvis5": (dict(social_a=CHOSEN_FORCE, visibility=5.0, herd_model="vicsek", herd_noise=0.0), 600.0),
    "dvis56": (dict(social_a=CHOSEN_FORCE, visibility=56.0, herd_model="vicsek", herd_noise=0.0), 400.0),
}


def path_of(name: str):
    return FOLDER / f"{name}.txt"


def main() -> None:
    jobs = []
    for name, (options, t_max) in RUNS.items():
        path = path_of(name)
        jobs.append((path, evacuate(path, scheme="tsdmd", agents=500, dt=DT, seed=SEED,
                                    t_max=t_max, output_dt=OUTPUT_DT, **options)))
    run_all(jobs)


if __name__ == "__main__":
    main()
