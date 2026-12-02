"""Validación del corte de la fuerza social: TSDMD, N = 500, A = 2000 N y visibilidad
total, con el corte en 1 m (el del motor) y en 2 m, y las mismas 10 semillas (211 a 220).

Uso: python scripts/run_corte.py
"""
from common import DT, RAW, evacuate, run_all

CUTOFFS = (1.0, 2.0)
SEEDS = range(211, 221)


def main() -> None:
    jobs = []
    for cutoff in CUTOFFS:
        for seed in SEEDS:
            path = RAW / "corte" / f"corte{cutoff:g}_seed{seed}.txt"
            jobs.append((path, evacuate(path, scheme="tsdmd", social_a=2000.0, social_cutoff=cutoff, dt=DT,
                                        seed=seed)))
    run_all(jobs)


if __name__ == "__main__":
    main()
