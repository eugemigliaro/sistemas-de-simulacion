"""Estudio 2, manada: TSDMD, N = 500, A = 1000 N (el del estudio 1), d_vis = 7 m, modelo de
Vicsek con versores y paredes, ruido eta de 0 a 1 de a 0,05, semillas 301 a 310 (las del
estudio 1: mismas posiciones iniciales) y t_max = 10 000 s. Cuadros cada 1 s, comprimidos,
para la polarización. Ver docs/decisiones.md.

Uso: python scripts/run_manada.py
"""
from common import DT, RAW, evacuate, run_all
from run_fuerza_social import CHOSEN_FORCE, SEEDS

NOISES = tuple(round(0.05 * k, 2) for k in range(21))
VISIBILITY = 7.0
T_MAX = 10_000.0
OUTPUT_DT = 1.0
FOLDER = RAW / "manada"


def path_of(noise: float, seed: int):
    return FOLDER / f"eta{noise:g}_seed{seed}.txt.gz"


def main() -> None:
    jobs = [(path_of(eta, s), evacuate(path_of(eta, s), scheme="tsdmd", agents=500, social_a=CHOSEN_FORCE,
                                       visibility=VISIBILITY, herd_model="vicsek", herd_noise=eta, dt=DT,
                                       seed=s, t_max=T_MAX, output_dt=OUTPUT_DT))
            for eta in NOISES for s in SEEDS]
    # Las de más ruido son las más largas: primero, para que no queden solas al final.
    run_all(sorted(jobs, key=lambda job: -float(job[1][job[1].index("--herd-noise") + 1])))


if __name__ == "__main__":
    main()
