"""Pilotos de las variantes de la regla de manada (ver docs/decisiones.md, "La trampa de la memoria").

N = 500, A = 2000 N, d_vis = 7 m, dt = 2 ms, semillas 401-403, corte a los T_MAX s. Variantes:
  fija      dirección propia sorteada al principio y reflejada [B26, p. 4]
  memoria   la dirección propia es la deseada anterior
  A         memoria + frustración: el que avanza menos de V_MIN en un intervalo sortea otra
  B         marcha (desplazamientos de los vecinos y memoria de la marcha propia) + frustración
  B_sin     marcha sin frustración

Escribe las corridas en experiments/raw/memoria/pilotos y resume t90 y salidas por variante y p.
Uso: python scripts/piloto_memoria.py [--workers 4]
"""
from __future__ import annotations

import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python" / "src"))
from tpfanalysis.io import read_run  # noqa: E402
from tpfanalysis.observables import t90  # noqa: E402

ENGINE = ROOT / "cpp" / "build" / "release" / "tpf"
OUT = ROOT / "experiments" / "raw" / "memoria" / "pilotos"
SEEDS = (401, 402, 403)
T_MAX = 1500.0
V_MIN = 0.15  # 0,1 v_d
PANICS = (0.0, 0.2, 0.5, 0.8, 1.0)

VARIANTS = {
    "fija": (["--herd-memory", "0"], PANICS),
    "memoria": (["--herd-memory", "1"], (0.2, 0.5, 0.8)),
    "A": (["--herd-memory", "1", "--herd-frustration", f"{V_MIN:g}"], PANICS),
    "B": (["--herd-memory", "1", "--herd-motion", "1", "--herd-frustration", f"{V_MIN:g}"], PANICS),
    "B_sin": (["--herd-memory", "1", "--herd-motion", "1"], PANICS),
}


def path_of(variant: str, panic: float, seed: int) -> Path:
    return OUT / f"{variant}_p{panic:g}_s{seed}.txt"


def run(variant: str, panic: float, seed: int) -> Path:
    path = path_of(variant, panic, seed)
    if path.exists() and "# exited" in path.read_text()[-400:]:
        return path
    options, _ = VARIANTS[variant]
    command = [str(ENGINE), "evacuate", "--scheme", "tsdmd", "--agents", "500", "--dt", "0.002",
               "--social-a", "2000", "--visibility", "7", "--panic", f"{panic:g}", "--seed", str(seed),
               "--t-max", f"{T_MAX:g}", "--output", str(path), *options]
    subprocess.run(command, check=True, stderr=subprocess.DEVNULL)
    return path


def main() -> None:
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 4
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [(v, p, s) for v, (_, panics) in VARIANTS.items() for p in panics for s in SEEDS]
    # Primero las más largas (las que se traban llegan a T_MAX).
    jobs.sort(key=lambda job: (job[0] not in ("memoria", "B_sin"), -job[1]))
    with ThreadPoolExecutor(workers) as pool:
        for job, _ in zip(jobs, pool.map(lambda job: run(*job), jobs)):
            print(f"listo {job[0]} p={job[1]:g} s{job[2]}", flush=True)

    print(f"\n{'variante':8} {'p':>4} | {'salen (de 500)':>15} | {'t90 por semilla (s)':>24} | última vista (s)")
    for variant, (_, panics) in VARIANTS.items():
        for panic in panics:
            runs = [read_run(path_of(variant, panic, seed)) for seed in SEEDS]
            exited = [int(r.summary["exited"]) for r in runs]
            times = [t90(r) for r in runs]
            last = [r.seen[:, 0].max() if len(r.seen) else np.nan for r in runs]
            t90_text = " ".join("—" if np.isnan(t) else f"{t:.0f}" for t in times)
            print(f"{variant:8} {panic:4.1f} | {min(exited):>6}–{max(exited):<8} | {t90_text:>24} | "
                  f"{np.nanmin(last):.0f}–{np.nanmax(last):.0f}")


if __name__ == "__main__":
    main()
