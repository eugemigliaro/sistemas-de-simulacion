"""Pilotos del modelo del grupo: Vicsek con versores de las velocidades y paredes (--herd-model vicsek).

N = 500, A = 2000 N, d_vis = 7 m, dt = 2 ms, semillas 401-403, corte a los T_MAX s, con
cuadros cada OUTPUT_DT s (comprimidos) para la polarización. Barre el ruido eta, en la
escala del TP2: giro uniforme en [-eta pi, eta pi], con eta en [0, 1].
Escribe en experiments/raw/vicsek/pilotos y resume, por eta: salidas, t90, tiempo de
búsqueda (cuando vio la puerta el 90 %) y polarización media de los que buscan, local (la
del estudio 2) y global (la del TP2), en los cuadros con al menos MIN_SEARCHING buscando.
Uso: python scripts/piloto_vicsek.py [--workers 4]
"""
from __future__ import annotations

import gzip
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python" / "src"))
from tpfanalysis.io import read_run  # noqa: E402
from tpfanalysis.observables import local_polarization, polarization, search_time, t90  # noqa: E402

ENGINE = ROOT / "cpp" / "build" / "release" / "tpf"
OUT = ROOT / "experiments" / "raw" / "vicsek" / "pilotos"
SEEDS = (401, 402, 403)
ETAS = (0.0, 0.25, 0.5, 0.75, 1.0)
VISIBILITY, T_MAX, OUTPUT_DT = 7.0, 1500.0, 1.0
MIN_SEARCHING = 20  # polarización: solo cuadros con al menos tantos agentes buscando


def path_of(eta: float, seed: int) -> Path:
    return OUT / f"eta{eta:g}_s{seed}.txt.gz"


def run(eta: float, seed: int) -> Path:
    path = path_of(eta, seed)
    if path.exists():
        return path
    command = [str(ENGINE), "evacuate", "--scheme", "tsdmd", "--agents", "500", "--dt", "0.002",
               "--social-a", "2000", "--visibility", f"{VISIBILITY:g}", "--herd-model", "vicsek",
               "--herd-noise", f"{eta:.17g}", "--seed", str(seed), "--t-max", f"{T_MAX:g}",
               "--output-dt", f"{OUTPUT_DT:g}"]
    partial = path.with_suffix(".partial")
    with gzip.open(partial, "wb", compresslevel=6) as out:
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        shutil.copyfileobj(process.stdout, out)
        if process.wait():
            raise RuntimeError(f"falló {' '.join(command)}")
    partial.rename(path)
    return path


def text(values, digits: int = 0) -> str:
    return " ".join("—" if np.isnan(v) else f"{v:.{digits}f}" for v in values)


def main() -> None:
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 4
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [(eta, seed) for eta in ETAS for seed in SEEDS]
    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(lambda job: run(*job), jobs))

    print(f"{'eta':>5} | {'salen':>9} | {'t90 (s)':>13} | {'búsqueda 90 % (s)':>17} | {'pol. local':>14} | pol. global")
    for eta in ETAS:
        exited, t90s, searches, polars, locals_ = [], [], [], [], []
        for seed in SEEDS:
            path = path_of(eta, seed)
            r = read_run(path)
            exited.append(int(r.summary["exited"]))
            t90s.append(t90(r))
            searches.append(search_time(r, 0.9))
            times, va, count = polarization(path, r)
            _, phi, _ = local_polarization(path, r)
            mask = count >= MIN_SEARCHING
            polars.append(float(np.mean(va[mask])) if mask.any() else np.nan)
            locals_.append(float(np.nanmean(phi[mask])) if mask.any() else np.nan)
        print(f"{eta:5.2f} | {min(exited):>4}–{max(exited):<4} | {text(t90s):>13} | {text(searches):>17} | "
              f"{text(locals_, 2):>14} | {text(polars, 2)}")


if __name__ == "__main__":
    main()
