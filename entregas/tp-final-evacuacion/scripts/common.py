"""Utilidades compartidas por los scripts: el motor, las carpetas, un ejecutor en paralelo
que saltea las salidas ya completas (las corridas se pueden interrumpir y relanzar) y la
tabla pareada de las validaciones numéricas. Las salidas con sufijo .gz se escriben
comprimidas (las que llevan cuadros)."""
from __future__ import annotations

import csv
import gzip
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / "cpp" / "build" / "release" / "tpf"
RAW = ROOT / "experiments" / "raw"
RESULTS = ROOT / "experiments" / "results"
sys.path.insert(0, str(ROOT / "python" / "src"))

from tpfanalysis.observables import specific_flow, t90  # noqa: E402
from tpfanalysis.stats import mean_ci95, mean_std  # noqa: E402

WORKERS = int(os.environ.get("TPF_WORKERS", "7"))

# Elegido con el test del dt (run_dt.py); ver docs/decisiones.md.
DT = 2e-3


def complete(path: Path) -> bool:
    """La salida terminó si tiene el pie con el resumen. Una .gz existe solo si terminó: se
    escribe con otro nombre y se renombra al final."""
    if not path.exists():
        return False
    if path.suffix == ".gz":
        return True
    with open(path, "rb") as fh:
        fh.seek(max(0, path.stat().st_size - 600))
        return b"# end_time" in fh.read()


def evacuate(path: Path, **options) -> list[str]:
    """Línea de comandos de `tpf evacuate` con las opciones dadas (guiones bajos -> guiones).
    Con una salida .gz el motor escribe en la salida estándar y run_all la comprime."""
    command = [str(ENGINE), "evacuate"]
    for key, value in options.items():
        command += [f"--{key.replace('_', '-')}", f"{value:g}" if isinstance(value, float) else str(value)]
    return command if path.suffix == ".gz" else command + ["--output", str(path)]


def run_all(jobs: list[tuple[Path, list[str]]], workers: int = WORKERS) -> None:
    """Corre (salida, comando) en paralelo; imprime el resumen de stderr de cada uno."""
    pending = [(path, command) for path, command in jobs if not complete(path)]
    print(f"{len(jobs)} corridas, {len(jobs) - len(pending)} ya hechas, {len(pending)} por correr "
          f"({workers} en paralelo)", flush=True)

    def one(job):
        path, command = job
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.suffix == ".gz":
            partial = path.with_suffix(".partial")
            with gzip.open(partial, "wb", compresslevel=6) as out, tempfile.TemporaryFile() as err:
                process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=err)
                shutil.copyfileobj(process.stdout, out)
                code = process.wait()
                err.seek(0)
                message = err.read().decode()
            if code:
                raise RuntimeError(f"falló {' '.join(command)}: {message}")
            partial.rename(path)
        else:
            result = subprocess.run(command, capture_output=True, text=True)
            message = result.stderr
        return f"{path.relative_to(RAW)}: {message.strip().splitlines()[-1] if message else ''}"

    with ThreadPoolExecutor(max_workers=workers) as pool:
        for line in pool.map(one, pending):
            print(line, flush=True)


def paired_rows(groups: dict[float, dict[int, object]], reference: float, name: str) -> list[dict]:
    """Una fila por condición (`groups[condición][semilla]` es una corrida): corridas, trabadas,
    y el caudal específico J/d y el t90, cada uno con su media y desvío entre realizaciones y
    con su diferencia pareada (misma semilla) contra la condición de referencia, media y
    semiancho del intervalo del 95 %."""
    rows = []
    for condition in sorted(groups, reverse=True):
        group = groups[condition]
        row = {name: condition, "runs": len(group),
               "clogged": sum(1 for r in group.values() if r.summary.get("clogged", 0))}
        for label, observable in (("specific_flow", specific_flow), ("t90", t90)):
            mean, std, n = mean_std(observable(r) for r in group.values())
            diff, half, _ = mean_ci95(observable(group[s]) - observable(groups[reference][s])
                                      for s in group if s in groups[reference])
            if condition == reference:
                diff, half = 0.0, float("nan")
            row.update({f"{label}_mean": mean, f"{label}_std": std, f"{label}_n": n,
                        f"{label}_diff_mean": diff, f"{label}_diff_half_ci95": half})
        rows.append(row)
    return rows


def write_rows(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
