"""Barrido extendido de A (apéndice del estudio 1): busca el A que hace máximo el caudal en la
configuración del estudio (N = 500, visibilidad total, sala de 50 m, puerta de 0,8 m). Mismas
opciones y semillas que run_fuerza_social.py, y A de 2250 a 10 000 N. Las salidas van a la
misma carpeta que las del barrido de A, así que resumen_fuerza_social_extendido.py junta los dos
en una sola curva, toda corrida en la misma computadora. Ver docs/decisiones.md (estudio 1).

Uso: python scripts/run_fuerza_social_extendido.py
"""
from common import DT, evacuate, run_all
from run_fuerza_social import SEEDS, path_of

EXTENDED_FORCES = (2250.0, 2500.0, 2750.0, 3000.0, 3250.0, 3500.0, 3750.0, 4000.0, 4500.0, 5000.0,
                   6000.0, 8000.0, 10_000.0)


def main() -> None:
    run_all([(path_of(a, s), evacuate(path_of(a, s), scheme="tsdmd", social_a=a, dt=DT, seed=s))
             for a in EXTENDED_FORCES for s in SEEDS])


if __name__ == "__main__":
    main()
