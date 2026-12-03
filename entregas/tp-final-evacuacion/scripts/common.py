"""Utilidades compartidas por los scripts: el motor, las carpetas, un ejecutor en paralelo
que saltea las salidas ya completas (las corridas se pueden interrumpir y relanzar) y la
tabla pareada de las validaciones numéricas."""
from __future__ import annotations

import csv
import os
import subprocess
import sys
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
    """La salida terminó si tiene el pie con el resumen."""
    if not path.exists():
        return False
    with open(path, "rb") as fh:
        fh.seek(max(0, path.stat().st_size - 600))
        return b"# end_time" in fh.read()


def evacuate(path: Path, **options) -> list[str]:
    """Línea de comandos de `tpf evacuate` con las opciones dadas (guiones bajos -> guiones)."""
    command = [str(ENGINE), "evacuate"]
    for key, value in options.items():
        command += [f"--{key.replace('_', '-')}", f"{value:g}" if isinstance(value, float) else str(value)]
    return command + ["--output", str(path)]


def run_all(jobs: list[tuple[Path, list[str]]], workers: int = WORKERS) -> None:
    """Corre (salida, comando) en paralelo; imprime el resumen de stderr de cada uno."""
    pending = [(path, command) for path, command in jobs if not complete(path)]
    print(f"{len(jobs)} corridas, {len(jobs) - len(pending)} ya hechas, {len(pending)} por correr "
          f"({workers} en paralelo)", flush=True)

    def one(job):
        path, command = job
        path.parent.mkdir(parents=True, exist_ok=True)
        result = subprocess.run(command, capture_output=True, text=True)
        return f"{path.relative_to(RAW)}: {result.stderr.strip().splitlines()[-1] if result.stderr else result.returncode}"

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
