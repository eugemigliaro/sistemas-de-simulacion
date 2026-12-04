"""Estudio 3, visibilidad: TSDMD, N = 500, A = 1000 N (el del estudio 1), modelo de Vicsek con
versores y paredes, y d_vis de 1 a 56 m: los valores de la propuesta más 3, 5 y 14 m, cerca de
los cruces. Dos ruidos: eta = 0 y eta = 0,4, el de menor t90 en el estudio 2. Semillas 301 a
310 (las de los estudios 1 y 2: mismas posiciones iniciales). t_max = 20 000 s: con
d_vis = 1 m y eta = 0, el piloto tardó hasta 6100 s en llegar al 90 % de las salidas. Cuadros
cada 1 s, comprimidos. Ver docs/decisiones.md.

Con d_vis = 56 m todos ven la puerta desde el principio (la esquina más lejana está a 55,7 m
de ella): es la visibilidad total del estudio 1, la referencia de las comparaciones pareadas.
Todas las corridas del estudio se hacen en la misma computadora, incluidas d_vis = 7 m (que
repite el estudio 2) y 56 m, porque las trayectorias cambian de una computadora a otra.

Uso: python scripts/run_visibilidad.py
"""
from common import DT, RAW, evacuate, run_all
from run_fuerza_social import CHOSEN_FORCE, SEEDS

VISIBILITIES = (1.0, 2.0, 3.0, 4.0, 5.0, 7.0, 10.0, 14.0, 20.0, 35.0, 56.0)
NOISES = (0.0, 0.4)
REFERENCE = 56.0  # todos ven la puerta desde t = 0
T_MAX = 20_000.0
OUTPUT_DT = 1.0
FOLDER = RAW / "visibilidad"


def path_of(visibility: float, noise: float, seed: int):
    return FOLDER / f"dvis{visibility:g}_eta{noise:g}_seed{seed}.txt.gz"


def main() -> None:
    jobs = [(path_of(d, eta, s), evacuate(path_of(d, eta, s), scheme="tsdmd", agents=500, social_a=CHOSEN_FORCE,
                                          visibility=d, herd_model="vicsek", herd_noise=eta, dt=DT, seed=s,
                                          t_max=T_MAX, output_dt=OUTPUT_DT))
            for d in VISIBILITIES for eta in NOISES for s in SEEDS]
    # Las de d_vis chico son las más largas: primero, para que no queden solas al final.
    run_all(sorted(jobs, key=lambda job: float(job[1][job[1].index("--visibility") + 1])))


if __name__ == "__main__":
    main()
