#!/usr/bin/env python3
"""Figuras de la presentación y valores.tex con los números que se citan en ella.

Reglas que se aplican acá [GPRES]:
- Ejes en palabras con la unidad entre paréntesis y sin título adentro (1.7, 1.8); los
  parámetros fijos van al costado, en la diapositiva.
- Puntos con símbolo y barra de error; las rectas entre puntos son solo guía para el ojo,
  nunca un ajuste (2.4.6).
- Escala logarítmica donde los datos cubren varios órdenes de magnitud (2.4.7), y potencias
  de 10 con supraíndice (1.9).
- Las cantidades se redondean a la cifra significativa del error (1.10).

Lee experiments/results/*.csv y, para las evoluciones temporales, las corridas de
experiments/raw (estudio 1) y las series que guardan resumen_manada.py y
resumen_visibilidad.py.

Uso: python scripts/build_figures.py
"""
from __future__ import annotations

import csv
import math
from decimal import ROUND_HALF_UP, Decimal

import matplotlib.ticker as ticker
import numpy as np

from common import RESULTS, ROOT
from run_fuerza_social import SEEDS, path_of as path_a
from run_manada import FOLDER as MANADA
from run_visibilidad import FOLDER as VISIBILIDAD
from tpfanalysis.io import read_run
from tpfanalysis.observables import population
from tpfanalysis.style import AQUA, BLUE, INK, MUTED, ORANGE, PURPLE, comma, comma_axis, plt, save

FIGURES = ROOT / "presentacion" / "figuras"
BAND = (1.25, 2.0)    # rango experimental de J/d en condiciones normales, p/(m·s) [T06, p. 22]
BAND_TEXT = "#16855d"
CHOSEN_ETA = 0.4      # el η del estudio 2 que pasa al estudio 3 (decisión del 04/12)
TRANSIENT = 20.0      # s: desde acá se promedia la polarización (resumen_manada.py)
N_AGENTS = 500


def table(name: str) -> list[dict[str, str]]:
    with open(RESULTS / name, newline="") as fh:
        return list(csv.DictReader(fh))


def column(rows, key) -> np.ndarray:
    return np.array([float(r[key]) if r[key] not in ("", "nan") else np.nan for r in rows])


def guide(axis, x, y, error=None, color=BLUE, marker="o", label=None, filled=True, linestyle="-"):
    """Puntos con su barra de error, unidos por rectas como guía para el ojo [GPRES 2.4.6]."""
    axis.errorbar(x, y, yerr=error, color=color, marker=marker, markersize=9, linewidth=1.4, capsize=4,
                  elinewidth=1.6, label=label, markerfacecolor=color if filled else "white", markeredgewidth=1.8,
                  linestyle=linestyle)


def band(axis, text: bool = True, left: bool = False) -> None:
    axis.axhspan(*BAND, color=AQUA, alpha=.18, linewidth=0)
    if text:
        axis.text(0.03 if left else 0.97, BAND[1] - 0.05, "rango experimental", transform=axis.get_yaxis_transform(),
                  ha="left" if left else "right", va="top", fontsize=17, color=BAND_TEXT)


def powers(axis, which: str = "x") -> None:
    """Potencias de 10 con supraíndice y coma decimal en un eje logarítmico [GPRES 1.9]."""
    def label(value, _):
        if value <= 0:
            return ""
        exponent = math.floor(math.log10(value) + 1e-9)
        mantissa = value / 10 ** exponent
        if abs(mantissa - 1) < 1e-6:
            return f"$10^{{{exponent}}}$"
        return f"${comma(mantissa, 0 if abs(mantissa - round(mantissa)) < 1e-6 else 1)}\\cdot10^{{{exponent}}}$"
    target = axis.xaxis if which == "x" else axis.yaxis
    target.set_major_formatter(ticker.FuncFormatter(label))
    target.set_minor_formatter(ticker.NullFormatter())


def corner(axis, text: str) -> None:
    """Qué valor del parámetro muestra el panel (hace de leyenda, no de título)."""
    axis.text(0.97, 0.96, text, transform=axis.transAxes, ha="right", va="top", fontsize=21, color=INK)


# ---------------------------------------------------------------- estudio 1
def poblacion_a() -> None:
    """n(t) con los dos A extremos, las 10 realizaciones [GPRES 2.4.2]."""
    figure, axis = plt.subplots(figsize=(7.4, 5.2))
    for force, color in ((0.0, ORANGE), (2000.0, BLUE)):
        for k, seed in enumerate(SEEDS):
            run = read_run(path_a(force, seed))
            times = np.linspace(0, run.summary["end_time"], 800)
            axis.plot(times, population(run, times), color=color, linewidth=1.3, alpha=.8,
                      label=f"$A$ = {force:g} N" if k == 0 else None)
    axis.axhline(0.1 * N_AGENTS, color=MUTED, linestyle=":", linewidth=1.6)
    axis.set_xlabel("Tiempo (s)")
    axis.set_ylabel("Agentes adentro")
    axis.set_xlim(0, None)
    axis.set_ylim(0, 510)
    axis.legend(loc="upper right")
    comma_axis(axis)
    save(figure, FIGURES / "poblacion-a")


def caudal_tiempo_a(rows, output: str, optimum: float | None = None) -> None:
    """J/d (arriba, con la banda experimental) y t90 (abajo) en función de A."""
    a = column(rows, "A")
    figure, (top, bottom) = plt.subplots(2, 1, figsize=(7.6, 7.4), sharex=True, gridspec_kw={"hspace": .12})
    band(top, left=optimum is None)
    guide(top, a, column(rows, "specific_flow_mean"), column(rows, "specific_flow_std"), BLUE)
    guide(bottom, a, column(rows, "t90_mean"), column(rows, "t90_std"), ORANGE, "s")
    if optimum is not None:
        for axis in (top, bottom):
            axis.axvline(optimum, color=MUTED, linestyle=":", linewidth=1.6)
    top.set_ylabel("Caudal específico\n(p/(m·s))")
    top.set_ylim(0, None)
    bottom.set_ylabel("$t_{90}$ (s)")
    bottom.set_xlabel("Fuerza social $A$ (N)")
    bottom.set_ylim(0, None)
    for axis in (top, bottom):
        comma_axis(axis)
    save(figure, FIGURES / output)


def caudal_n() -> None:
    """J/d y la fracción de la cola que toca a otro, en función de N (A calibrado)."""
    rows, door = table("fuerza-social-n.csv"), table("fuerza-social-puerta.csv")
    figure, (top, bottom) = plt.subplots(2, 1, figsize=(7.6, 7.4), sharex=True, gridspec_kw={"hspace": .12})
    band(top)
    guide(top, column(rows, "N"), column(rows, "specific_flow_mean"), column(rows, "specific_flow_std"), BLUE)
    guide(bottom, column(door, "N"), 100 * column(door, "touching"), None, ORANGE, "s")
    top.set_ylabel("Caudal específico\n(p/(m·s))")
    top.set_ylim(0, None)
    bottom.set_ylabel("Cola que toca\na otro agente (%)")
    bottom.set_ylim(0, 105)
    bottom.set_xlabel("Cantidad de agentes $N$")
    for axis in (top, bottom):
        comma_axis(axis)
    save(figure, FIGURES / "caudal-n")


# ---------------------------------------------------------------- estudio 2
def series_eta(noise: float, seed: int):
    return np.load(MANADA / "series" / f"eta{noise:g}_seed{seed}.npz")


def manada_tiempo() -> None:
    """Izquierda: s(t). Derecha: φ(t) de cada realización hasta que vio la salida la mitad (lo
    que entra en el escalar); con pocos buscando, φ fluctúa y ya no describe a la manada."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(14.4, 5.4), gridspec_kw={"wspace": .3})
    for noise, color in ((0.0, BLUE), (1.0, ORANGE)):
        for k, seed in enumerate(SEEDS):
            data = series_eta(noise, seed)
            label = f"$\\eta$ = {comma(noise)}" if k == 0 else None
            left.plot(data["time"], data["searching"] / N_AGENTS, color=color, linewidth=1.3, alpha=.8, label=label)
            half = np.argmax(data["searching"] <= N_AGENTS / 2) if (data["searching"] <= N_AGENTS / 2).any() \
                else len(data["time"])
            right.plot(data["time"][:half], data["phi"][:half], color=color, linewidth=1.3, alpha=.8, label=label)
    left.axhline(0.1, color=MUTED, linestyle=":", linewidth=1.6)
    right.axvline(TRANSIENT, color=MUTED, linestyle=":", linewidth=1.6)
    left.set_ylabel("Fracción que no vio la salida")
    right.set_ylabel("Polarización local\nde los que buscan")
    for axis in (left, right):
        axis.set_xscale("log")
        axis.set_xlim(1, 1.1e4)
        axis.set_ylim(0, 1.02)
        axis.set_xlabel("Tiempo (s)")
        powers(axis)
        comma_axis(axis, "y")
    handles, labels = left.get_legend_handles_labels()
    figure.legend(handles, labels, loc="lower center", bbox_to_anchor=(0.5, 0.96), ncol=2, fontsize=20)
    save(figure, FIGURES / "manada-tiempo")


def t90_eta() -> None:
    rows = table("manada.csv")
    eta = column(rows, "eta")
    figure, axis = plt.subplots(figsize=(7.6, 5.4))
    guide(axis, eta, column(rows, "search90_mean"), column(rows, "search90_std"), PURPLE, "^", "Búsqueda $t_b$")
    guide(axis, eta, column(rows, "t90_mean"), column(rows, "t90_std"), ORANGE, "o", "$t_{90}$")
    axis.set_yscale("log")
    axis.set_xlabel("Ruido de la manada $\\eta$")
    axis.set_ylabel("Tiempo (s)")
    axis.legend(loc="upper left")
    powers(axis, "y")
    comma_axis(axis, "x")
    save(figure, FIGURES / "t90-eta")


def polarizacion_barrido() -> None:
    rows = table("manada.csv")
    figure, axis = plt.subplots(figsize=(7.4, 5.2))
    guide(axis, column(rows, "eta"), column(rows, "polarization_mean"), column(rows, "polarization_std"), BLUE)
    axis.set_xlabel("Ruido de la manada $\\eta$")
    axis.set_ylabel("Polarización local media\nen el estacionario")
    axis.set_ylim(0, 1.05)
    comma_axis(axis)
    save(figure, FIGURES / "polarizacion-barrido")


def diferencia_eta() -> None:
    rows = [r for r in table("manada.csv") if float(r["eta"]) <= 0.5]
    figure, axis = plt.subplots(figsize=(7.4, 5.2))
    axis.axhline(0, color=MUTED, linewidth=1.4)
    guide(axis, column(rows, "eta"), column(rows, "t90_diff_mean"), column(rows, "t90_diff_half_ci95"), ORANGE)
    axis.set_xlabel("Ruido de la manada $\\eta$")
    axis.set_ylabel("$t_{90}$ − $t_{90}$ si todos\nven la salida (s)")
    axis.yaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"{v:g}".replace("-", "−").replace(".", ",")))
    comma_axis(axis, "x")
    save(figure, FIGURES / "diferencia-eta")


# ---------------------------------------------------------------- estudio 3
def series_dvis(visibility: float, noise: float, seed: int):
    return np.load(VISIBILIDAD / "series" / f"dvis{visibility:g}_eta{noise:g}_seed{seed}.npz")


def visibilidad_tiempo() -> None:
    """Un panel por d_vis, los dos extremos y 5 m (el caudal máximo): fracción adentro y fracción
    que no vio la salida (media de las 10 realizaciones). Entre las dos curvas, los que ya vieron
    la salida y siguen adentro."""
    figure, axes = plt.subplots(1, 3, figsize=(14.4, 5.4), sharey=True, gridspec_kw={"wspace": .08})
    grid = np.logspace(0, np.log10(2e4), 600)
    for axis, visibility in zip(axes, (1.0, 5.0, 56.0)):
        inside, searching = [], []
        for seed in SEEDS:
            data = series_dvis(visibility, 0.0, seed)
            inside.append(np.interp(grid, data["time"], data["inside"], right=data["inside"][-1]) / N_AGENTS)
            searching.append(np.interp(grid, data["time"], data["searching"], right=data["searching"][-1]) / N_AGENTS)
        inside, searching = np.mean(inside, axis=0), np.mean(searching, axis=0)
        axis.fill_between(grid, searching, inside, color=ORANGE, alpha=.3, linewidth=0)
        axis.plot(grid, inside, color=INK, linewidth=2.2, label="Adentro")
        axis.plot(grid, searching, color=BLUE, linewidth=2.2, linestyle="--", label="No vio la salida")
        axis.set_xscale("log")
        axis.set_xlim(1, 2e4)
        axis.set_ylim(0, 1.02)
        axis.set_xticks([10, 100, 1000, 10000])  # sin 10^0: se pisaría con el 10^4 del panel vecino
        corner(axis, f"$d_{{vis}}$ = {visibility:g} m")
        powers(axis)
        comma_axis(axis, "y")
    figure.supxlabel("Tiempo (s)", y=-0.02, fontsize=22)
    axes[0].set_ylabel("Fracción de los agentes")
    axes[0].legend(loc="lower left")
    save(figure, FIGURES / "visibilidad-tiempo")


def cruce_dvis() -> None:
    """Búsqueda y t90 en función de d_vis, un panel por η, con el t90 de visibilidad total."""
    rows = table("visibilidad.csv")
    total = np.mean([float(r["t90_mean"]) for r in rows if float(r["visibility"]) == 56.0])
    figure, axes = plt.subplots(1, 2, figsize=(10.4, 5.4), sharey=True, gridspec_kw={"wspace": .08})
    for axis, noise in zip(axes, (0.0, CHOSEN_ETA)):
        sub = [r for r in rows if abs(float(r["eta"]) - noise) < 1e-9 and float(r["visibility"]) < 56.0]
        d = column(sub, "visibility")
        axis.axhline(total, color=MUTED, linestyle="--", linewidth=1.8)
        guide(axis, d, column(sub, "search90_mean"), column(sub, "search90_std"), BLUE, "o", "Búsqueda $t_b$")
        guide(axis, d, column(sub, "t90_mean"), column(sub, "t90_std"), ORANGE, "s", "$t_{90}$", filled=False)
        axis.set_xscale("log")
        axis.set_yscale("log")
        axis.set_xlim(0.8, 45)
        corner(axis, f"$\\eta$ = {comma(noise, 0 if noise == 0 else 1)}")
        powers(axis, "y")
        axis.xaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"{v:g}"))
        axis.set_xticks([1, 2, 5, 10, 20])
        axis.xaxis.set_minor_formatter(ticker.NullFormatter())
    figure.supxlabel("Distancia de visibilidad (m)", y=-0.02, fontsize=22)
    axes[0].set_ylabel("Tiempo (s)")
    handles, labels = axes[0].get_legend_handles_labels()
    figure.legend(handles, labels, loc="lower center", bbox_to_anchor=(0.5, 0.95), ncol=2, fontsize=20)
    save(figure, FIGURES / "cruce-dvis")


def caudal_espera_dvis() -> None:
    rows = table("visibilidad.csv")
    figure, (top, bottom) = plt.subplots(2, 1, figsize=(7.6, 7.4), sharex=True, gridspec_kw={"hspace": .12})
    band(top, text=False)
    for noise, color, marker in ((0.0, BLUE, "o"), (CHOSEN_ETA, ORANGE, "s")):
        sub = [r for r in rows if abs(float(r["eta"]) - noise) < 1e-9]
        d = column(sub, "visibility")
        label = f"$\\eta$ = {comma(noise, 0 if noise == 0 else 1)}"
        guide(top, d, column(sub, "specific_flow_mean"), column(sub, "specific_flow_std"), color, marker, label)
        guide(bottom, d, column(sub, "wait_mean"), column(sub, "wait_std"), color, marker, label)
    top.set_ylabel("Caudal específico\n(p/(m·s))")
    top.set_ylim(0, None)
    bottom.set_ylabel("Espera desde que\nve la salida (s)")
    bottom.set_xlabel("Distancia de visibilidad (m)")
    bottom.set_xscale("log")
    bottom.set_xticks([1, 2, 5, 10, 20, 50])
    bottom.xaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"{v:g}"))
    bottom.xaxis.set_minor_formatter(ticker.NullFormatter())
    for axis in (top, bottom):
        comma_axis(axis, "y")
    top.legend(loc="lower right")
    save(figure, FIGURES / "caudal-espera-dvis")


# ---------------------------------------------------------------- punto extra
def extra_tiempos() -> None:
    """Seis curvas: el híbrido en función de T* y TSDMD y EDMD (no dependen de T*), con los
    radios del TP5 y con todos iguales. Rectas horizontales con la banda de un desvío."""
    rows = table("extra-tiempos.csv")
    cases = {"dispersos": ("radios del TP5", "-", True, 1 / 1.08), "iguales": ("radios iguales", "--", False, 1.08)}
    pure = {"tsdmd": (ORANGE, "TSDMD"), "edmd": (BLUE, "EDMD")}
    stars = sorted({float(r["t_star"]) for r in rows if r["t_star"]})
    left, right = min(stars) / 1.8, max(stars) * 1.8
    figure, axis = plt.subplots(figsize=(7.6, 5.8))
    for case, (text, line, filled, shift) in cases.items():
        selected = [r for r in rows if r["case"] == case]
        for scheme, (color, name) in pure.items():
            row = next(r for r in selected if r["scheme"] == scheme)
            mean, std = 1e3 * float(row["wall_finished_mean"]), 1e3 * float(row["wall_finished_std"])
            axis.axhspan(mean - std, mean + std, color=color, alpha=.08 if filled else .05, linewidth=0)
            axis.plot([left, right], [mean, mean], color=color, linestyle=line, linewidth=2.4, label=f"{name}, {text}")
        hybrid = sorted((r for r in selected if r["scheme"] == "hybrid"), key=lambda r: float(r["t_star"]))
        x = np.array([float(r["t_star"]) for r in hybrid]) * shift
        guide(axis, x, [1e3 * float(r["wall_finished_mean"]) for r in hybrid],
              [1e3 * float(r["wall_finished_std"]) for r in hybrid], PURPLE, "o" if filled else "D",
              f"Híbrido, {text}", filled, linestyle="none")
    axis.set_xscale("log")
    axis.set_xlim(left, right)
    axis.set_ylim(0, None)
    axis.set_xlabel("$T^*$ del híbrido (s)")
    axis.set_ylabel("Tiempo de ejecución (ms)")
    powers(axis)
    handles, labels = axis.get_legend_handles_labels()
    order = [labels.index(f"{name}, {cases[c][0]}") for c in cases for name in ("Híbrido", "TSDMD", "EDMD")]
    axis.legend([handles[i] for i in order], [labels[i] for i in order], loc="lower center",
                bbox_to_anchor=(0.5, 1.0), ncol=2, fontsize=17, columnspacing=1.0, handlelength=2.0)
    save(figure, FIGURES / "extra-tiempos")


# ---------------------------------------------------------------- apéndice
def caudal_a_extendido() -> None:
    rows = table("fuerza-social-a-extendido.csv")
    best = max(rows, key=lambda r: float(r["specific_flow_mean"]))
    caudal_tiempo_a(rows, "caudal-a-extendido", optimum=float(best["A"]))


def validacion(name: str, key: str, label: str, output: str, scientific: bool) -> None:
    rows = sorted(table(name), key=lambda r: float(r[key]))
    x = column(rows, key)
    figure, (top, bottom) = plt.subplots(2, 1, figsize=(7.2, 6.6), sharex=True, gridspec_kw={"hspace": .12})
    guide(top, x, column(rows, "specific_flow_mean"), column(rows, "specific_flow_std"), BLUE)
    guide(bottom, x, column(rows, "t90_mean"), column(rows, "t90_std"), ORANGE, "s")
    top.set_ylabel("Caudal específico\n(p/(m·s))")
    bottom.set_ylabel("$t_{90}$ (s)")
    bottom.set_xlabel(label)
    for axis in (top, bottom):
        comma_axis(axis)
    if scientific:
        bottom.set_xscale("log")
        bottom.set_xticks(x)
        powers(bottom)
    else:
        bottom.set_xticks(x)
    save(figure, FIGURES / output)


# ---------------------------------------------------------------- valores.tex
def digits(error: float) -> int:
    """Decimales que corresponden a la primera cifra significativa del error [GPRES 1.10]."""
    if not np.isfinite(error) or error <= 0:
        return 2
    return max(0, -int(np.floor(np.log10(error))))


def half_up(value: float, decimals: int) -> float:
    """Redondeo con la mitad hacia arriba, sin el error de la representación binaria (0,15 -> 0,2)."""
    quantum = Decimal(1).scaleb(-decimals)
    return float(Decimal(repr(value)).quantize(quantum, rounding=ROUND_HALF_UP))


def pm(mean: float, error: float, unit: str = "") -> str:
    """Media ± error, con el error en una cifra significativa y la media hasta esa cifra [T00, p. 70]."""
    d = digits(error)
    rounded = half_up(error, d)
    d = digits(rounded)  # 0,96 -> 1,0: la cifra significativa se corre un lugar
    rounded = half_up(error, d)
    text = f"${comma(half_up(mean, d), d)} \\pm {comma(rounded, d)}$"
    return f"{text} {unit}" if unit else text


def between(rows, noise: float, total: float) -> tuple[float, float]:
    """Los dos d_vis consecutivos entre los que la búsqueda cruza el t90 de visibilidad total."""
    sub = sorted((r for r in rows if abs(float(r["eta"]) - noise) < 1e-9), key=lambda r: float(r["visibility"]))
    for low, high in zip(sub, sub[1:]):
        if float(low["search90_mean"]) > total >= float(high["search90_mean"]):
            return float(low["visibility"]), float(high["visibility"])
    raise ValueError(f"la búsqueda no cruza el t90 total con eta = {noise}")


def valores() -> None:
    out: dict[str, str] = {}
    a = {float(r["A"]): r for r in table("fuerza-social-a.csv")}
    out["trabadasACero"] = str(int(a[0.0]["clogged"]))
    out["jdAMil"] = pm(float(a[1000.0]["specific_flow_mean"]), float(a[1000.0]["specific_flow_std"]), "p/(m$\\cdot$s)")

    n = {int(r["N"]): r for r in table("fuerza-social-n.csv")}
    drop = 1 - float(n[1000]["specific_flow_mean"]) / float(n[100]["specific_flow_mean"])
    out["caidaN"] = f"un {round(100 * drop):d} \\%"
    above = [k for k, r in n.items() if float(r["specific_flow_mean"]) > BAND[1]]
    out["nMinBanda"] = str(min(k for k in n if k > max(above))) if above else str(min(n))
    door = {int(r["N"]): r for r in table("fuerza-social-puerta.csv")}
    out["contactoNCien"] = f"{round(100 * float(door[100]['touching'])):d} \\%"
    out["contactoNMil"] = f"{round(100 * float(door[1000]['touching'])):d} \\%"

    manada = [r for r in table("manada.csv") if float(r["eta"]) <= 0.5]
    faster = [r for r in manada if float(r["t90_diff_mean"]) + float(r["t90_diff_half_ci95"]) < 0]
    out["etaRapidos"] = f"{len(faster)} de {len(manada)}"
    best_eta = min(manada, key=lambda r: float(r["t90_diff_mean"]))
    out["etaMejor"] = comma(float(best_eta["eta"]), 2).rstrip("0").rstrip(",")
    out["difEtaMejor"] = pm(-float(best_eta["t90_diff_mean"]), float(best_eta["t90_diff_half_ci95"]), "s")

    vis = table("visibilidad.csv")
    total = np.mean([float(r["t90_mean"]) for r in vis if float(r["visibility"]) == 56.0])
    for name, noise in (("cruceEtaCero", 0.0), ("cruceEtaCuatro", CHOSEN_ETA)):
        sub = {float(r["visibility"]): r for r in vis if abs(float(r["eta"]) - noise) < 1e-9}
        # Si en un d_vis la búsqueda no se distingue del t90 total (difiere menos que su desvío),
        # el cruce cae ahí; si no, entre los dos d_vis consecutivos que lo encierran.
        close = [d for d, r in sub.items() if d < 56.0 and
                 abs(float(r["search90_mean"]) - total) < float(r["search90_std"])]
        if close:
            out[name] = f"cerca de {min(close):g} m"
            out[name + "Corto"] = f"{min(close):g} m"
        else:
            low, high = between(vis, noise, total)
            out[name] = f"entre {low:g} y {high:g} m"
            out[name + "Corto"] = f"{high:g} m"
    best = max((r for r in vis if float(r["visibility"]) < 56.0), key=lambda r: float(r["specific_flow_mean"]))
    out["jdMaxDvis"] = (pm(float(best["specific_flow_mean"]), float(best["specific_flow_std"]), "p/(m$\\cdot$s)")
                        + f", con $d_{{\\mathrm{{vis}}}} = {float(best['visibility']):g}$ m y "
                        + f"$\\eta = {comma(float(best['eta']), 0 if float(best['eta']) == 0 else 1)}$")
    full = next(r for r in vis if float(r["visibility"]) == 56.0)
    out["esperaTotal"] = pm(float(full["wait_mean"]), float(full["wait_std"]), "s")

    extended = table("fuerza-social-a-extendido.csv")
    top = max(extended, key=lambda r: float(r["specific_flow_mean"]))
    out["aOptimo"] = f"{float(top['A']):g} N"
    out["jdOptimo"] = pm(float(top["specific_flow_mean"]), float(top["specific_flow_std"]))
    same = [float(r["A"]) for r in extended
            if abs(float(r["flow_diff_best_mean"])) <= float(r["flow_diff_best_half_ci95"] or 0) or r is top]
    out["aOptimoRango"] = (f"Sin diferencia significativa con el máximo: de {min(same):g} a {max(same):g} N"
                           if len(same) > 1 else "Distinto de todos los demás $A$ con el intervalo del 95 \\%")

    lines = [f"\\expandafter\\newcommand\\csname {key}\\endcsname{{{value}}}" for key, value in out.items()]
    (ROOT / "presentacion" / "valores.tex").write_text("\n".join(lines) + "\n")
    print(f"valores.tex: {len(out)} valores")


def main() -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    builds = {
        "poblacion-a": poblacion_a,
        "caudal-a": lambda: caudal_tiempo_a(table("fuerza-social-a.csv"), "caudal-a"),
        "caudal-n": caudal_n,
        "manada-tiempo": manada_tiempo, "t90-eta": t90_eta, "polarizacion-barrido": polarizacion_barrido,
        "diferencia-eta": diferencia_eta,
        "visibilidad-tiempo": visibilidad_tiempo, "cruce-dvis": cruce_dvis, "caudal-espera-dvis": caudal_espera_dvis,
        "extra-tiempos": extra_tiempos,
        "caudal-a-extendido": caudal_a_extendido,
        "dt-validacion": lambda: validacion("dt.csv", "dt", "Paso temporal $\\Delta t$ (s)", "dt-validacion", True),
        "corte-validacion": lambda: validacion("corte.csv", "cutoff", "Corte de la fuerza social (m)",
                                               "corte-validacion", False),
    }
    done = []
    for name, build in builds.items():
        try:
            build()
            done.append(name)
        except (FileNotFoundError, KeyError, StopIteration) as error:
            print(f"{name}: falta {error}")
    valores()
    print(f"{len(done)} de {len(builds)} figuras en {FIGURES.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
