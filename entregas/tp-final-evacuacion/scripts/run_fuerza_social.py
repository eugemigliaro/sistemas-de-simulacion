"""Estudio 1: TSDMD, visibilidad total (todos van a la puerta desde el principio), dt = 2 ms
y las mismas 10 semillas (301 a 310) en todos los puntos. Ver docs/decisiones.md.

- Barrido de A: N = 500 y A en {0, 100, 250, 500, 750, 1000, 1500, 2000} N.
- Barrido de N: el A elegido en el barrido de A (1000 N) y N de 100 a 1000, de a 100, en la
  misma sala de 50 m.

Uso: python scripts/run_fuerza_social.py
"""
from common import DT, RAW, evacuate, run_all

FORCES = (0.0, 100.0, 250.0, 500.0, 750.0, 1000.0, 1500.0, 2000.0)
CHOSEN_FORCE = 1000.0  # J/d dentro del rango experimental y más cerca de su centro
AGENTS = tuple(range(100, 1001, 100))
SEEDS = range(301, 311)
FOLDER = RAW / "fuerza-social"


def path_of(force: float, seed: int):
    return FOLDER / "a" / f"A{force:g}_seed{seed}.txt"


def path_of_agents(agents: int, seed: int):
    return FOLDER / "n" / f"N{agents}_seed{seed}.txt"


def main() -> None:
    jobs = [(path_of(a, s), evacuate(path_of(a, s), scheme="tsdmd", social_a=a, dt=DT, seed=s))
            for a in FORCES for s in SEEDS]
    jobs += [(path_of_agents(n, s), evacuate(path_of_agents(n, s), scheme="tsdmd", agents=n,
                                              social_a=CHOSEN_FORCE, dt=DT, seed=s))
             for n in AGENTS for s in SEEDS]
    run_all(jobs)


if __name__ == "__main__":
    main()
