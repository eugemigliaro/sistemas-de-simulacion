"""Test estadístico del paso temporal con fuerza social: TSDMD, N = 500, A = 2000 N y
visibilidad total, con dt en {2; 1; 0,5} ms y las mismas 10 semillas (201 a 210), como el
del TP5. A = 2000 N es el mayor del estudio 1; el caso A = 0 es el test del TP5.

Uso: python scripts/run_dt.py
"""
from common import RAW, evacuate, run_all

DTS = (2e-3, 1e-3, 5e-4)
SEEDS = range(201, 211)


def main() -> None:
    jobs = []
    for dt in DTS:
        for seed in SEEDS:
            path = RAW / "dt" / f"dt{dt:g}_seed{seed}.txt"
            jobs.append((path, evacuate(path, scheme="tsdmd", social_a=2000.0, dt=dt, seed=seed)))
    run_all(jobs)


if __name__ == "__main__":
    main()
