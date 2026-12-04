"""Punto extra (del TP5; pedido por Parisi el 01/12 y aclarado el 02/12): el punto c del TP5
con todos los radios iguales al centro de su rango, (0,18 + 0,25)/2 = 0,215 m, comparado con
el punto c del TP5 corrido en la misma tanda y en la misma computadora. Solo interesa el
tiempo de reloj (wall-clock) de las simulaciones.

Sistema del punto c del TP5: N = 60, sala de 50 m, puerta de 0,8 m, sin fuerza social
(A = 0) y con visibilidad total, segundo target "alejarse", dt = 2 ms, semillas 501 a 520.
En cada caso de radios: TSDMD, EDMD puro y el híbrido tal cual quedó en el TP5 (recuperación
por el SFM) con cada T* del barrido del TP5. Con A = 0 y visibilidad total, este motor
reproduce exactamente el del TP5 (docs/decisiones.md).

Casos:
- "dispersos": radios uniformes en [0,18; 0,25] m, como en el TP5;
- "iguales": todos de 0,215 m, y por eso todos de 80 kg (masa proporcional al área).

Siempre 4 corridas a la vez, como el punto c del TP5, y con la computadora sin otras tareas.
Las corridas de los dos casos se intercalan, para que compartan las condiciones de la máquina.
Guarda los datos del equipo en experiments/results/extra-maquina.json.

Uso: python scripts/run_extra.py
"""
from __future__ import annotations

import json
import os
import platform
import subprocess

from common import DT, RAW, RESULTS, evacuate, run_all

WORKERS = 4
AGENTS = 60
SEEDS = range(501, 521)
T_STARS = (0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0)
RADII = {"dispersos": (0.18, 0.25), "iguales": (0.215, 0.215)}
FOLDER = RAW / "extra"


def configs() -> dict[str, dict]:
    """Esquema y opciones de cada configuración: TSDMD, EDMD y el híbrido con cada T*."""
    out = {"tsdmd": {"scheme": "tsdmd"}, "edmd": {"scheme": "edmd"}}
    for t_star in T_STARS:
        out[f"hybrid_tstar{t_star:g}"] = {"scheme": "hybrid", "relaxation": "kicks", "t_star": t_star}
    return out


def path_of(case: str, config: str, seed: int):
    return FOLDER / case / f"{config}_seed{seed}.txt"


def machine() -> None:
    info = {"platform": platform.platform(), "cpu_count": os.cpu_count(), "python": platform.python_version(),
            "workers": WORKERS}
    for command in (["lscpu"], ["g++", "--version"], ["git", "rev-parse", "HEAD"]):
        try:
            info[command[0]] = subprocess.run(command, capture_output=True, text=True, check=True).stdout.strip()
        except (OSError, subprocess.CalledProcessError):
            pass
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "extra-maquina.json").write_text(json.dumps(info, indent=1, ensure_ascii=False))


def main() -> None:
    machine()
    jobs = []
    for seed in SEEDS:
        for config, options in configs().items():
            for case, (low, high) in RADII.items():
                path = path_of(case, config, seed)
                jobs.append((path, evacuate(path, agents=AGENTS, radius_min=low, radius_max=high, social_a=0.0,
                                            second_target="away", dt=DT, seed=seed, **options)))
    run_all(jobs, workers=WORKERS)


if __name__ == "__main__":
    main()
