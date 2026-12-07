#!/usr/bin/env python3
"""Figuras de la presentación y del informe, y valores.tex con los números que se citan.

Reglas que se aplican acá [GPRES]:
- Ejes en palabras con la unidad entre paréntesis, sin título adentro de la figura (1.7, 1.8).
- Puntos con símbolo y barras de error; las rectas entre puntos son solo guía para el ojo,
  nunca un ajuste (2.4.6).
- Escala logarítmica donde los datos cubren varios órdenes de magnitud (2.4.7).
- Los parámetros fijos no van adentro de la figura: van al costado, en la diapositiva (1.7).
- Las cantidades se redondean a la cifra significativa del error (1.10).

Uso: python scripts/build_figures.py
"""
from __future__ import annotations

import csv
import shutil
from pathlib import Path

import numpy as np

from common import RESULTS, ROOT
from run_fuerza_social import FORCES, SEEDS, path_of as path_a, path_of_agents
from run_manada import NOISES, path_of as path_eta
from run_manada import FOLDER as MANADA
from run_visibilidad import NOISES as VIS_NOISES, VISIBILITIES, path_of as path_dvis
from run_visibilidad import FOLDER as VISIBILIDAD
from tpfanalysis.io import read_run
from tpfanalysis.observables import population, t90
from tpfanalysis.style import AQUA, BLUE, ORANGE, PURPLE, YELLOW, comma, comma_axis, plt, save

FIGURES = ROOT / "presentacion" / "figuras"
# Rango experimental del caudal específico en condiciones normales, en p/(m·s) [T06, p. 22].
BAND = (1.25, 2.0)
CHOSEN_ETA = 0.4


def table(name: str) -> list[dict[str, str]]:
    with open(RESULTS / name, newline="") as fh:
        return list(csv.DictReader(fh))


def column(rows, key, dtype=float):
    return np.array([dtype(r[key]) if r[key] not in ("", "nan") else np.nan for r in rows])


def guide(axis, x, y, error=None, color=BLUE, marker="o", label=None):
    """Puntos con su barra de error, unidos por rectas como guía para el ojo [GPRES 2.4.6]."""
    axis.errorbar(x, y, yerr=error, color=color, marker=marker, markersize=9, linewidth=1.4,
                  capsize=4, elinewidth=1.6, label=label)


def digits(error: float) -> int:
    """Decimales que corresponden a la primera cifra significativa del error [GPRES 1.10]."""
    if not np.isfinite(error) or error <= 0:
        return 2
    return max(0, -int(np.floor(np.log10(error))))


def pm(mean: float, error: float, unit: str = "") -> str:
    d = digits(error)
    cola = f"\\,{unit}" if unit else ""
    return f"$({comma(mean, d)} \\pm {comma(error, d)})${cola}" if unit else \
           f"${comma(mean, d)} \\pm {comma(error, d)}$"


def one(value: float, decimals: int, unit: str = "") -> str:
    return f"{comma(value, decimals)}\\,{unit}" if unit else comma(value, decimals)


# ---------------------------------------------------------------- estudio 1
def poblacion_a() -> None:
    """n(t) con los dos A extremos, las 10 realizaciones [GPRES 2.4.2]."""
    figure, axis = plt.subplots(figsize=(7.4, 5.2))
    for force, color in ((0.0, ORANGE), (2000.0, BLUE)):
        for k, seed in enumerate(SEEDS):
            run = read_run(path_a(force, seed))
            times = np.linspace(0, np.nanmax([run.summary["end_time"], 1.0]), 600)
            axis.plot(times, population(run, times), color=color, linewidth=1.2, alpha=.75,
                      label=f"$A = {force:g}$ N" if k == 0 else None)
    axis.axhline(50, color="#52514e", linestyle=":", linewidth=1.4)
    axis.text(axis.get_xlim()[1] * .98, 62, "10 % de $N$", ha="right", fontsize=17, color="#52514e")
    axis.set_xlabel("Tiempo (s)")
    axis.set_ylabel("Agentes adentro")
    axis.set_xlim(0, None)
    axis.set_ylim(0, 510)
    axis.legend(loc="upper right")
    comma_axis(axis)
    save(figure, FIGURES / "poblacion-a")


def caudal_a() -> None:
    rows = table("fuerza-social-a.csv")
    a, jd, jd_s = column(rows, "A"), column(rows, "specific_flow_mean"), column(rows, "specific_flow_std")
    t, t_s = column(rows, "t90_mean"), column(rows, "t90_std")
    figure, (top, bottom) = plt.subplots(2, 1, figsize=(7.6, 7.4), sharex=True,
                                         gridspec_kw={"hspace": .12})
    top.axhspan(*BAND, color=AQUA, alpha=.16)
    guide(top, a, jd, jd_s, BLUE)
    top.set_ylabel("Caudal específico\n(p/(m·s))")
    top.set_ylim(0, None)
    guide(bottom, a, t, t_s, ORANGE, "s")
    bottom.set_ylabel("$t_{90}$ (s)")
    bottom.set_xlabel("Fuerza social $A$ (N)")
    bottom.set_ylim(0, None)
    for axis in (top, bottom):
        comma_axis(axis)
    save(figure, FIGURES / "caudal-a")


def caudal_n() -> None:
    rows = table("fuerza-social-n.csv")
    n, jd, jd_s = column(rows, "N"), column(rows, "specific_flow_mean"), column(rows, "specific_flow_std")
    figure, axis = plt.subplots(figsize=(7.4, 5.2))
    axis.axhspan(*BAND, color=AQUA, alpha=.16)
    axis.text(980, BAND[1] - .08, "rango experimental", ha="right", va="top", fontsize=17, color="#1b7a58")
    guide(axis, n, jd, jd_s, BLUE)
    axis.set_xlabel("Cantidad de agentes $N$")
    axis.set_ylabel("Caudal específico (p/(m·s))")
    axis.set_ylim(0, None)
    comma_axis(axis)
    save(figure, FIGURES / "caudal-n")


def contacto_n() -> None:
    rows = table("fuerza-social-puerta.csv")
    n = column(rows, "N")
    figure, axis = plt.subplots(figsize=(7.4, 5.2))
    guide(axis, n, 100 * column(rows, "touching"), None, ORANGE, "o", "Tocan a otro agente")
    axis.set_xlabel("Cantidad de agentes $N$")
    axis.set_ylabel("Agentes de la cola que\ntocan a otro (%)")
    axis.set_ylim(0, 105)
    twin = axis.twinx()
    twin.plot(n, column(rows, "near_median"), color=BLUE, marker="s", markersize=9, linewidth=1.4,
              label="Agentes a menos de 2 m")
    twin.set_ylabel("Agentes a menos de\n2 m de la salida", color=BLUE)
    twin.tick_params(axis="y", colors=BLUE)
    twin.set_ylim(0, 45)
    twin.grid(False)
    lines = axis.get_legend_handles_labels()[0] + twin.get_legend_handles_labels()[0]
    axis.legend(lines, [h.get_label() for h in lines], loc="center right", fontsize=17)
    comma_axis(axis)
    save(figure, FIGURES / "contacto-n")


# ---------------------------------------------------------------- estudio 2
def series_eta(noise: float, seed: int):
    return np.load(MANADA / "series" / f"eta{noise:g}_seed{seed}.npz")


def busqueda_eta() -> None:
    figure, axis = plt.subplots(figsize=(7.2, 5.4))
    for noise, color in ((0.0, BLUE), (1.0, ORANGE)):
        for k, seed in enumerate(SEEDS):
            data = series_eta(noise, seed)
            axis.plot(data["time"], data["searching"] / 500, color=color, linewidth=1.2, alpha=.75,
                      label=f"$\\eta = {comma(noise)}$" if k == 0 else None)
    axis.axhline(0.1, color="#52514e", linestyle=":", linewidth=1.4)
    axis.set_xscale("log")
    axis.set_xlim(1, 1.1e4)
    axis.set_ylim(0, 1.02)
    axis.set_xlabel("Tiempo (s)")
    axis.set_ylabel("Fracción que no vio la salida")
    axis.legend(loc="lower left")
    comma_axis(axis, "y")
    save(figure, FIGURES / "busqueda-eta")


def polarizacion_eta() -> None:
    figure, axis = plt.subplots(figsize=(7.2, 5.4))
    for noise, color in ((0.0, BLUE), (1.0, ORANGE)):
        for k, seed in enumerate(SEEDS):
            data = series_eta(noise, seed)
            axis.plot(data["time"], data["phi"], color=color, linewidth=1.2, alpha=.7,
                      label=f"$\\eta = {comma(noise)}$" if k == 0 else None)
    data = series_eta(0.0, SEEDS[0])
    seen = data["searching"] <= 250
    end = data["time"][np.argmax(seen)] if seen.any() else data["time"][-1]
    axis.axvspan(20, end, color=AQUA, alpha=.15)
    axis.set_xscale("log")
    axis.set_xlim(1, 1.1e4)
    axis.set_ylim(0, 1.02)
    axis.set_xlabel("Tiempo (s)")
    axis.set_ylabel("Polarización local\nde los que buscan")
    axis.legend(loc="lower left")
    comma_axis(axis, "y")
    save(figure, FIGURES / "polarizacion-eta")


def t90_eta() -> None:
    rows = table("manada.csv")
    eta = column(rows, "eta")
    figure, axis = plt.subplots(figsize=(7.6, 5.4))
    guide(axis, eta, column(rows, "search90_mean"), column(rows, "search90_std"), PURPLE, "^",
          "Búsqueda del 90 %")
    guide(axis, eta, column(rows, "t90_mean"), column(rows, "t90_std"), ORANGE, "o", "$t_{90}$")
    axis.set_yscale("log")
    axis.set_xlabel("Ruido de la manada $\\eta$")
    axis.set_ylabel("Tiempo (s)")
    axis.legend(loc="upper left")
    comma_axis(axis, "x")
    save(figure, FIGURES / "t90-eta")


def polarizacion_barrido() -> None:
    rows = table("manada.csv")
    figure, axis = plt.subplots(figsize=(7.4, 5.2))
    guide(axis, column(rows, "eta"), column(rows, "polarization_mean"),
          column(rows, "polarization_std"), BLUE)
    axis.set_xlabel("Ruido de la manada $\\eta$")
    axis.set_ylabel("Polarización local media\nen el estacionario")
    axis.set_ylim(0, 1.05)
    comma_axis(axis)
    save(figure, FIGURES / "polarizacion-barrido")


def diferencia_eta() -> None:
    rows = [r for r in table("manada.csv") if float(r["eta"]) <= 0.5]
    eta = column(rows, "eta")
    figure, axis = plt.subplots(figsize=(7.4, 5.2))
    axis.axhline(0, color="#52514e", linewidth=1.4)
    guide(axis, eta, column(rows, "t90_diff_mean"), column(rows, "t90_diff_half_ci95"), ORANGE)
    axis.set_xlabel("Ruido de la manada $\\eta$")
    axis.set_ylabel("$t_{90}$ − $t_{90}$ con\nvisibilidad total (s)")
    comma_axis(axis)
    save(figure, FIGURES / "diferencia-eta")


# ---------------------------------------------------------------- estudio 3
def series_dvis(visibility: float, noise: float, seed: int):
    return np.load(VISIBILIDAD / "series" / f"dvis{visibility:g}_eta{noise:g}_seed{seed}.npz")


def poblacion_dvis() -> None:
    figure, axis = plt.subplots(figsize=(7.2, 5.4))
    for visibility, color in ((1.0, ORANGE), (56.0, BLUE)):
        for k, seed in enumerate(SEEDS):
            data = series_dvis(visibility, 0.0, seed)
            axis.plot(data["time"], data["inside"], color=color, linewidth=1.2, alpha=.75,
                      label=f"$d_{{vis}} = {visibility:g}$ m" if k == 0 else None)
    axis.axhline(50, color="#52514e", linestyle=":", linewidth=1.4)
    axis.set_xscale("log")
    axis.set_xlim(1, 2.1e4)
    axis.set_ylim(0, 510)
    axis.set_xlabel("Tiempo (s)")
    axis.set_ylabel("Agentes adentro")
    axis.legend(loc="lower left")
    comma_axis(axis, "y")
    save(figure, FIGURES / "poblacion-dvis")


def busqueda_dvis() -> None:
    figure, axis = plt.subplots(figsize=(7.2, 5.4))
    for visibility, color in ((1.0, ORANGE), (56.0, BLUE)):
        for k, seed in enumerate(SEEDS):
            data = series_dvis(visibility, 0.0, seed)
            axis.plot(data["time"], data["searching"] / 500, color=color, linewidth=1.2, alpha=.75,
                      label=f"$d_{{vis}} = {visibility:g}$ m" if k == 0 else None)
    axis.axhline(0.1, color="#52514e", linestyle=":", linewidth=1.4)
    axis.set_xscale("log")
    axis.set_xlim(1, 2.1e4)
    axis.set_ylim(0, 1.02)
    axis.set_xlabel("Tiempo (s)")
    axis.set_ylabel("Fracción que no vio la salida")
    axis.legend(loc="lower left")
    comma_axis(axis, "y")
    save(figure, FIGURES / "busqueda-dvis")


def cruce_dvis() -> None:
    rows = table("visibilidad.csv")
    figure, axis = plt.subplots(figsize=(7.8, 5.6))
    total = np.nanmean([float(r["t90_mean"]) for r in rows if float(r["visibility"]) == 56.0])
    axis.axhline(total, color="#52514e", linestyle="--", linewidth=1.6)
    for noise, color, marker in ((0.0, BLUE, "o"), (CHOSEN_ETA, ORANGE, "s")):
        sub = [r for r in rows if abs(float(r["eta"]) - noise) < 1e-9]
        d = column(sub, "visibility")
        etiqueta = f"$\\eta$ = {comma(noise, 0 if noise == 0 else 1)}"
        guide(axis, d, column(sub, "search90_mean"), column(sub, "search90_std"), color, marker,
              f"Búsqueda, {etiqueta}")
        axis.plot(d, column(sub, "t90_mean"), color=color, marker=marker, markersize=7,
                  markerfacecolor="white", linewidth=1.2, linestyle=":",
                  label=f"$t_{{90}}$, {etiqueta}")
    axis.set_xscale("log")
    axis.set_yscale("log")
    axis.set_xlabel("Distancia de visibilidad $d_{vis}$ (m)")
    axis.set_ylabel("Tiempo (s)")
    axis.legend(loc="upper right", fontsize=16)
    save(figure, FIGURES / "cruce-dvis")


def caudal_espera_dvis() -> None:
    rows = table("visibilidad.csv")
    figure, (top, bottom) = plt.subplots(2, 1, figsize=(7.6, 7.4), sharex=True,
                                         gridspec_kw={"hspace": .12})
    top.axhspan(*BAND, color=AQUA, alpha=.16)
    for noise, color, marker in ((0.0, BLUE, "o"), (CHOSEN_ETA, ORANGE, "s")):
        sub = [r for r in rows if abs(float(r["eta"]) - noise) < 1e-9]
        d = column(sub, "visibility")
        label = f"$\\eta$ = {comma(noise, 0 if noise == 0 else 1)}"
        guide(top, d, column(sub, "specific_flow_mean"), column(sub, "specific_flow_std"),
              color, marker, label)
        guide(bottom, d, column(sub, "wait_mean"), column(sub, "wait_std"), color, marker, label)
    top.set_ylabel("Caudal específico\n(p/(m·s))")
    top.set_ylim(0, None)
    bottom.set_ylabel("Espera desde que\nve la salida (s)")
    bottom.set_xlabel("Distancia de visibilidad $d_{vis}$ (m)")
    for axis in (top, bottom):
        axis.set_xscale("log")
    top.legend(loc="lower right")
    save(figure, FIGURES / "caudal-espera-dvis")


# ---------------------------------------------------------------- apéndice
def validacion(name: str, key: str, label: str, output: str) -> None:
    rows = sorted(table(name), key=lambda r: float(r[key]))
    x = column(rows, key)
    figure, (top, bottom) = plt.subplots(2, 1, figsize=(7.2, 6.6), sharex=True,
                                         gridspec_kw={"hspace": .12})
    guide(top, x, column(rows, "specific_flow_mean"), column(rows, "specific_flow_std"), BLUE)
    top.set_ylabel("Caudal específico\n(p/(m·s))")
    guide(bottom, x, column(rows, "t90_mean"), column(rows, "t90_std"), ORANGE, "s")
    bottom.set_ylabel("$t_{90}$ (s)")
    bottom.set_xlabel(label)
    for axis in (top, bottom):
        comma_axis(axis)
    save(figure, FIGURES / output)


def copiar_existentes() -> None:
    """Figuras que generan otros scripts."""
    for source, target in ((ROOT / "figuras" / "extra-tiempos", FIGURES / "extra-tiempos"),):
        for suffix in (".pdf", ".png"):
            if source.with_suffix(suffix).exists():
                FIGURES.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source.with_suffix(suffix), target.with_suffix(suffix))
    orbits = VISIBILIDAD / "diagnostico" / "orbitas.png"
    if orbits.exists():
        shutil.copy2(orbits, FIGURES / "orbitas.png")


# ---------------------------------------------------------------- valores.tex
def valores() -> None:
    out: dict[str, str] = {}
    a = {float(r["A"]): r for r in table("fuerza-social-a.csv")}
    n = {int(r["N"]): r for r in table("fuerza-social-n.csv")}
    for key, force in (("jdASieteCincuenta", 750.0), ("jdAMil", 1000.0)):
        row = a[force]
        out[key] = pm(float(row["specific_flow_mean"]), float(row["specific_flow_std"]))
    for key, agents in (("jdNCien", 100), ("jdNMil", 1000)):
        row = n[agents]
        out[key] = pm(float(row["specific_flow_mean"]), float(row["specific_flow_std"])) + " p/(m·s)"

    manada = {float(r["eta"]): r for r in table("manada.csv")}
    for key, noise in (("tNoventaEtaSeisDecimas", 0.6), ("tNoventaEtaUno", 1.0)):
        row = manada[noise]
        out[key] = pm(float(row["t90_mean"]), float(row["t90_std"])) + " s"
    out["phiEtaUno"] = pm(float(manada[1.0]["polarization_mean"]), float(manada[1.0]["polarization_std"]))
    ventana = [manada[e] for e in (0.25, 0.3, 0.35, 0.4)]
    peor = min(float(r["t90_diff_mean"]) for r in ventana)
    mejor = max(float(r["t90_diff_mean"]) for r in ventana)
    out["difEtaRango"] = f"${comma(-mejor, 0)}$ a ${comma(-peor, 0)}$ s menos"

    try:
        vis = table("visibilidad.csv")
    except FileNotFoundError:
        vis = []
    if vis:
        por = {(float(r["eta"]), float(r["visibility"])): r for r in vis}
        total = por[(0.0, 56.0)]
        out["tNoventaTotal"] = pm(float(total["t90_mean"]), float(total["t90_std"])) + " s"
        out["esperaTotal"] = pm(float(total["wait_mean"]), float(total["wait_std"])) + " s"
        cinco = por[(0.0, 5.0)]
        out["difDvisCinco"] = pm(-float(cinco["t90_diff_mean"]), float(cinco["t90_diff_half_ci95"])) + " s"
        uno = por[(0.0, 1.0)]
        out["jdDvisUno"] = pm(float(uno["specific_flow_mean"]), float(uno["specific_flow_std"])) + " p/(m·s)"
        out["busquedaDvisUnoEtaCero"] = pm(float(uno["search90_mean"]), float(uno["search90_std"])) + " s"

    lines = [rf"\expandafter\newcommand\csname {k}\endcsname{{{v}}}" for k, v in out.items()]
    (ROOT / "presentacion" / "valores.tex").write_text("\n".join(lines) + "\n")
    print(f"valores.tex: {len(out)} valores")


def main() -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    hechas = []
    for name, build in (
        ("poblacion-a", poblacion_a), ("caudal-a", caudal_a), ("caudal-n", caudal_n),
        ("contacto-n", contacto_n),
        ("busqueda-eta", busqueda_eta), ("polarizacion-eta", polarizacion_eta),
        ("t90-eta", t90_eta), ("polarizacion-barrido", polarizacion_barrido),
        ("diferencia-eta", diferencia_eta),
        ("poblacion-dvis", poblacion_dvis), ("busqueda-dvis", busqueda_dvis),
        ("cruce-dvis", cruce_dvis), ("caudal-espera-dvis", caudal_espera_dvis),
        ("dt-validacion", lambda: validacion("dt.csv", "dt", "Paso temporal $\\Delta t$ (s)",
                                             "dt-validacion")),
        ("corte-validacion", lambda: validacion("corte.csv", "cutoff",
                                                "Corte de la fuerza social (m)", "corte-validacion")),
    ):
        try:
            build()
            hechas.append(name)
        except (FileNotFoundError, KeyError) as error:
            print(f"{name}: falta {error}")
    copiar_existentes()
    valores()
    print(f"{len(hechas)} figuras en {FIGURES.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
