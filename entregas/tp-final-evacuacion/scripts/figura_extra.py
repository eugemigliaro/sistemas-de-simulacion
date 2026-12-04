"""Figura del punto extra: tiempo de reloj de las corridas que terminan en función de T*, con los
radios del TP5 (uniformes en [0,18; 0,25] m) y con todos los radios iguales (0,215 m). Seis
curvas: el híbrido (puntos, uno por T*), TSDMD y EDMD (rectas horizontales con la banda de un
desvío), cada uno con los dos casos de radios. Barras: desvío estándar entre realizaciones.

Lee experiments/results/extra-tiempos.csv (resumen_extra.py) y escribe figuras/extra-tiempos.pdf
y .png.
Uso: python scripts/figura_extra.py
"""
from __future__ import annotations

import csv

import matplotlib.pyplot as plt
import numpy as np

from common import RESULTS, ROOT
from tpfanalysis import style

FIGURES = ROOT / "figuras"
CASES = {  # caso: (texto, estilo de línea, relleno de los marcadores, corrimiento en x)
    "dispersos": ("radios del TP5", "-", True, 1 / 1.07),
    "iguales": ("radios iguales", "--", False, 1.07),
}
PURE = {"tsdmd": (style.STEP, "TSDMD"), "edmd": (style.EVENT, "EDMD")}


def main() -> None:
    with open(RESULTS / "extra-tiempos.csv") as fh:
        rows = list(csv.DictReader(fh))
    figure, axis = plt.subplots(figsize=(10.5, 6.2))
    stars = sorted({float(r["t_star"]) for r in rows if r["t_star"]})
    left, right = min(stars) / 1.8, max(stars) * 1.8
    for case, (text, line, filled, shift) in CASES.items():
        selected = [r for r in rows if r["case"] == case]
        for scheme, (color, name) in PURE.items():
            row = next(r for r in selected if r["scheme"] == scheme)
            mean, std = 1e3 * float(row["wall_finished_mean"]), 1e3 * float(row["wall_finished_std"])
            axis.axhspan(mean - std, mean + std, color=color, alpha=0.08 if filled else 0.05, linewidth=0)
            axis.plot([left, right], [mean, mean], color=color, linestyle=line, linewidth=2.2,
                      label=f"{name}, {text}")
        hybrid = sorted((r for r in selected if r["scheme"] == "hybrid"), key=lambda r: float(r["t_star"]))
        x = np.array([float(r["t_star"]) for r in hybrid]) * shift
        mean = np.array([1e3 * float(r["wall_finished_mean"]) for r in hybrid])
        std = np.array([1e3 * float(r["wall_finished_std"]) for r in hybrid])
        axis.errorbar(x, mean, yerr=std, color=style.PURPLE, marker="o" if filled else "D", capsize=4,
                      linestyle="none", markerfacecolor=style.PURPLE if filled else "white",
                      label=f"Híbrido, {text}")
    axis.set_xscale("log")
    axis.set_xlim(left, right)
    axis.set_ylim(bottom=0)
    axis.set_xlabel("T* (s)")
    axis.set_ylabel("Tiempo de ejecución (ms)")
    style.comma_axis(axis, "x")
    handles, labels = axis.get_legend_handles_labels()
    order = [labels.index(f"{name}, {CASES[c][0]}") for name in ("Híbrido", "TSDMD", "EDMD") for c in CASES]
    axis.legend([handles[i] for i in order], [labels[i] for i in order], loc="upper center",
                bbox_to_anchor=(0.5, 1.22), ncol=3, fontsize=15)
    style.save(figure, FIGURES / "extra-tiempos")
    print(f"figura en {FIGURES / 'extra-tiempos.png'}")


if __name__ == "__main__":
    main()
