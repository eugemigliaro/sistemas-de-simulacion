"""Animación de la trampa de la memoria en la regla de manada (ver docs/decisiones.md).

Dos variantes de la regla con la misma semilla, N = 500, A = 2000 N, d_vis = 7 m y p = 0,5,
lado a lado (por defecto, con memoria a la izquierda y con la dirección propia fija a la
derecha). Los que no ven la puerta llevan una flecha con su dirección deseada; abajo, los
agentes adentro y los que todavía no vieron la puerta en las dos corridas.

Escribe experiments/raw/memoria/<izq>_vs_<der>.mp4, un fotograma por cada instante de
POSTERS y <izq>_esquina.png: la esquina inferior izquierda de la variante de la izquierda,
ampliada (donde queda atrapada la manada con memoria).
Uso: python scripts/anim_memoria.py [--comparar <izq> <der>] [--rerun] [--hasta <t>] [--solo-esquina]
     variantes: memoria, fija, A, B, B_sin (piloto_memoria.py), vicsek0, vicsek05, vicsek075; --hasta: prueba corta
"""
from __future__ import annotations

import gzip
import shutil
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.collections import EllipseCollection  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Polygon  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python" / "src"))
from tpfanalysis.io import Frame, iter_frames, read_run  # noqa: E402
from tpfanalysis.observables import population, unseen  # noqa: E402

ENGINE = ROOT / "cpp" / "build" / "release" / "tpf"
OUT = ROOT / "experiments" / "raw" / "memoria"
SEED, PANIC, VISIBILITY, OUTPUT_DT, T_MAX = 401, 0.5, 7.0, 0.5, 700.0
FPS = 30  # con cuadros cada 0,5 s: 15 veces el tiempo real
POSTERS = (20.0, 60.0, 150.0, 400.0)
CORNER_TIMES = (30.0, 60.0, 150.0)
CORNER_SIZE = 9.0  # lado de la esquina ampliada, en metros
ARROW = 1.6  # largo de las flechas, en metros

SEES, BLIND = "#1baf7a", "#eb6834"      # ve la puerta / la busca
INK, MUTED, WALL, GRID = "#0b0b0b", "#52514e", "#3a3936", "#dddcd8"
FAR = np.array([-1e3, -1e3])

HELBING = ["--panic", f"{PANIC:g}"]  # las variantes de la regla de Helbing usan p = PANIC
# nombre: (opciones del motor, título, subtítulo, color)
VARIANTS = {
    "memoria": ([*HELBING, "--herd-memory", "1"], "Con memoria", "la dirección propia es la deseada anterior",
                "#7b4fc9"),
    "fija": ([*HELBING, "--herd-memory", "0"], "Dirección propia fija",
             "sorteada al principio y reflejada en las paredes", "#2a78d6"),
    "A": ([*HELBING, "--herd-memory", "1", "--herd-frustration", "0.15"], "A: memoria y frustración",
          "el que no avanza (< 0,15 m/s) sortea otra dirección", "#b07a00"),
    "B": ([*HELBING, "--herd-memory", "1", "--herd-motion", "1", "--herd-frustration", "0.15"],
          "B: marcha y frustración", "sigue los desplazamientos de los vecinos y el suyo", "#3d3d3d"),
    "B_sin": ([*HELBING, "--herd-memory", "1", "--herd-motion", "1"], "B: marcha",
              "sigue los desplazamientos de los vecinos y el suyo", "#3d3d3d"),
    # Modelo del grupo: Vicsek con versores de las velocidades y paredes, con ruido eta.
    "vicsek0": (["--herd-model", "vicsek", "--herd-noise", "0"], "Vicsek, η = 0",
                "versores de las velocidades a menos de d_vis; evita las paredes que ve", "#7b4fc9"),
    # η en la escala del TP2: giro uniforme en [-η π, η π].
    "vicsek05": (["--herd-model", "vicsek", "--herd-noise", "0.5"], "Vicsek, η = 0,5",
                 "versores de las velocidades a menos de d_vis; evita las paredes que ve", "#b07a00"),
    "vicsek075": (["--herd-model", "vicsek", "--herd-noise", "0.75"], "Vicsek, η = 0,75",
                  "versores de las velocidades a menos de d_vis; evita las paredes que ve", "#b07a00"),
}


def simulate(name: str, rerun: bool) -> Path:
    panic = f"_p{PANIC:g}" if "--panic" in VARIANTS[name][0] else ""
    path = OUT / f"{name}{panic}_s{SEED}.txt.gz"
    if path.exists() and not rerun:
        return path
    OUT.mkdir(parents=True, exist_ok=True)
    command = [str(ENGINE), "evacuate", "--scheme", "tsdmd", "--agents", "500", "--dt", "0.002",
               "--social-a", "2000", "--visibility", f"{VISIBILITY:g}",
               "--seed", str(SEED), "--t-max", f"{T_MAX:g}", "--output-dt", f"{OUTPUT_DT:g}",
               *VARIANTS[name][0]]
    partial = path.with_suffix(".partial")
    with gzip.open(partial, "wb", compresslevel=6) as out:
        process = subprocess.Popen(command, stdout=subprocess.PIPE)
        shutil.copyfileobj(process.stdout, out)
        if process.wait():
            raise RuntimeError(f"falló {' '.join(command)}")
    partial.rename(path)
    return path


def comma(value: float, decimals: int = 0) -> str:
    return f"{value:.{decimals}f}".replace(".", ",")


def room(axis, side: float, door: float) -> None:
    left, right = 0.5 * (side - door), 0.5 * (side + door)
    # Zona desde la que se ve la puerta: a menos de d_vis del segmento de la puerta.
    a = np.linspace(np.pi, 0.5 * np.pi, 40)
    b = np.linspace(0.5 * np.pi, 0.0, 40)
    outline = np.vstack([np.c_[left + VISIBILITY * np.cos(a), VISIBILITY * np.sin(a)],
                         np.c_[right + VISIBILITY * np.cos(b), VISIBILITY * np.sin(b)]])
    axis.add_patch(Polygon(outline, closed=True, facecolor=SEES, alpha=0.10, edgecolor=SEES, linestyle="--",
                           linewidth=1.2))
    for xs, ys in (([0, left], [0, 0]), ([right, side], [0, 0]), ([0, 0], [0, side]), ([side, side], [0, side]),
                   ([0, side], [side, side])):
        axis.plot(xs, ys, color=WALL, linewidth=2.5, solid_capstyle="butt")
    axis.set_xlim(-0.8, side + 0.8)
    axis.set_ylim(-1.5, side + 0.8)
    axis.set_aspect("equal")
    axis.axis("off")


def corner(name: str, path: Path, run) -> Path:
    """Esquina inferior izquierda de la variante `name` en CORNER_TIMES: discos en
    tamaño real y la dirección deseada de los que buscan la puerta."""
    figure, axes = plt.subplots(1, len(CORNER_TIMES), figsize=(5.0 * len(CORNER_TIMES), 5.6), dpi=110)
    pending = dict(zip(CORNER_TIMES, axes))
    seen = dict(zip(run.seen[:, 1].astype(int), run.seen[:, 0]))
    for frame in iter_frames(path):
        axis = next((a for t, a in pending.items() if abs(frame.time - t) < 1e-6), None)
        if axis is None:
            continue
        blind = np.array([seen.get(i, np.inf) > frame.time for i in frame.ids])
        d = 2 * run.radius[frame.ids]
        axis.add_collection(EllipseCollection(d, d, np.zeros(len(d)), units="xy", offsets=frame.position,
                                              offset_transform=axis.transData, edgecolors="none",
                                              facecolors=np.where(blind[:, None],
                                                                  [matplotlib.colors.to_rgb(BLIND)],
                                                                  [matplotlib.colors.to_rgb(SEES)])))
        e = frame.heading[blind]
        axis.quiver(frame.position[blind, 0], frame.position[blind, 1], e[:, 0], e[:, 1], angles="xy",
                    scale_units="xy", scale=1.0 / 0.55, width=0.006, headwidth=3.5, headlength=4.0, color=INK,
                    alpha=0.8, zorder=3)
        axis.plot([-0.05, CORNER_SIZE], [0, 0], color=WALL, linewidth=3)
        axis.plot([0, 0], [-0.05, CORNER_SIZE], color=WALL, linewidth=3)
        axis.set_xlim(-0.4, CORNER_SIZE)
        axis.set_ylim(-0.4, CORNER_SIZE)
        axis.set_aspect("equal")
        axis.axis("off")
        here = blind & (frame.position[:, 0] < CORNER_SIZE) & (frame.position[:, 1] < CORNER_SIZE)
        speed = np.median(np.linalg.norm(frame.velocity[here], axis=1)) if here.any() else 0.0
        axis.set_title(f"t = {comma(frame.time)} s", fontsize=17, color=INK)
        axis.text(0.5, -0.06, f"{here.sum()} buscan la puerta; rapidez mediana {comma(speed, 2)} m/s",
                  transform=axis.transAxes, ha="center", fontsize=13, color=MUTED)
        del pending[frame.time if frame.time in pending else min(pending, key=lambda t: abs(t - frame.time))]
        if not pending:
            break
    _, title, _, color = VARIANTS[name]
    figure.suptitle(f"{title}: esquina inferior izquierda ({comma(CORNER_SIZE)} m de lado; "
                    f"la puerta está a {comma(0.5 * float(run.params['side']))} m)", fontsize=17, color=color)
    figure.subplots_adjust(left=0.01, right=0.99, top=0.86, bottom=0.08, wspace=0.05)
    output = OUT / f"{name}_esquina.png"
    figure.savefig(output)
    plt.close(figure)
    return output


def main() -> None:
    rerun = "--rerun" in sys.argv
    until = float(sys.argv[sys.argv.index("--hasta") + 1]) if "--hasta" in sys.argv else None
    chosen = (sys.argv[sys.argv.index("--comparar") + 1: sys.argv.index("--comparar") + 3]
              if "--comparar" in sys.argv else ["memoria", "fija"])
    tag = "_vs_".join(chosen)
    variants = [(name, *VARIANTS[name][1:]) for name in chosen]
    paths = [simulate(name, rerun) for name in chosen]
    runs = [read_run(path) for path in paths]
    print(corner(chosen[0], paths[0], runs[0]))
    if "--solo-esquina" in sys.argv:
        return
    side, door = float(runs[0].params["side"]), float(runs[0].params["door"])
    n = runs[0].agents
    end = max(float(run.summary["end_time"]) for run in runs)

    figure = plt.figure(figsize=(13.0, 11.0), dpi=100)
    grid = figure.add_gridspec(1, 2, left=0.02, right=0.98, top=0.875, bottom=0.335, wspace=0.04)
    panels = []
    for k, (run, (_, title, subtitle, color)) in enumerate(zip(runs, variants)):
        axis = figure.add_subplot(grid[0, k])
        room(axis, side, door)
        axis.text(0.5, 1.065, title, transform=axis.transAxes, ha="center", fontsize=19, color=color,
                  fontweight="bold")
        axis.text(0.5, 1.02, subtitle, transform=axis.transAxes, ha="center", fontsize=13, color=MUTED)
        d = 2 * run.radius
        disks = EllipseCollection(d, d, np.zeros(n), units="xy", offsets=np.tile(FAR, (n, 1)),
                                  offset_transform=axis.transData, edgecolors="none")
        axis.add_collection(disks)
        arrows = axis.quiver(np.full(n, FAR[0]), np.full(n, FAR[1]), np.zeros(n), np.zeros(n), angles="xy",
                             scale_units="xy", scale=1.0 / ARROW, width=0.0022, headwidth=4.0, headlength=4.5,
                             color=INK, alpha=0.55, zorder=3)
        counter = axis.text(0.5, -0.035, "", transform=axis.transAxes, ha="center", fontsize=14, color=INK)
        panels.append((disks, arrows, counter))

    legend = [Line2D([], [], marker="o", linestyle="", markersize=9, color=SEES, label="ve (o vio) la puerta"),
              Line2D([], [], marker="o", linestyle="", markersize=9, color=BLIND, label="la busca"),
              Line2D([], [], marker=r"$\rightarrow$", linestyle="", markersize=16, color=INK,
                     label="su dirección deseada"),
              Line2D([], [], color=SEES, linestyle="--", linewidth=1.2, label=f"a {comma(VISIBILITY)} m de la puerta")]
    figure.legend(handles=legend, loc="upper center", bbox_to_anchor=(0.5, 0.995), ncol=4, frameon=False,
                  fontsize=14, handletextpad=0.3, columnspacing=1.6)

    series = figure.add_axes((0.075, 0.105, 0.905, 0.17))
    series.set_xlim(0, end)
    series.set_ylim(0, n * 1.04)
    series.set_xlabel("Tiempo (s)", fontsize=15)
    series.set_ylabel("Agentes", fontsize=15)
    series.tick_params(labelsize=13, colors=MUTED)
    series.grid(color=GRID, linewidth=0.8)
    for spine in ("top", "right"):
        series.spines[spine].set_visible(False)
    times = np.arange(0.0, end + OUTPUT_DT, OUTPUT_DT)
    curves = []
    for run, (*_, color) in zip(runs, variants):
        inside = population(run, times)
        searching = unseen(run, times)
        (a,) = series.plot([], [], color=color, linewidth=2.2)
        (b,) = series.plot([], [], color=color, linewidth=1.8, linestyle="--")
        curves.append((inside, searching, a, b))
    cursor = series.axvline(0.0, color=MUTED, linewidth=1.0)
    series.legend(handles=[*(Line2D([], [], color=color, linewidth=2.2, label=title)
                             for _, title, _, color in variants),
                           Line2D([], [], color=MUTED, linewidth=2.2, label="adentro"),
                           Line2D([], [], color=MUTED, linewidth=1.8, linestyle="--", label="sin ver la puerta")],
                  loc="upper right", ncol=2, frameon=False, fontsize=13)
    panic_text = f"p = {comma(PANIC, 1)}, " if all("--panic" in VARIANTS[name][0] for name in chosen) else ""
    clock = figure.text(0.5, 0.015, "", ha="center", fontsize=15, color=INK)

    figure.canvas.draw()
    width, height = figure.canvas.get_width_height()
    video = OUT / (f"{tag}.mp4" if until is None else "prueba.mp4")
    if until is not None:
        times = times[times <= until]
    writer = imageio_ffmpeg.write_frames(str(video), (width, height), fps=FPS, quality=5, macro_block_size=1,
                                         pix_fmt_out="yuv420p")
    writer.send(None)
    seen = [dict(zip(run.seen[:, 1].astype(int), run.seen[:, 0])) for run in runs]
    pending = list(POSTERS)
    streams = [iter_frames(path) for path in paths]
    last = [None, None]
    try:
        for k, t in enumerate(times):
            for v, stream in enumerate(streams):
                frame = last[v]
                if frame is None or frame.time < t - 1e-9:
                    # Terminada la corrida, la sala queda vacía.
                    frame = next(stream, None) or Frame(t, np.zeros(0, dtype=int), np.zeros((0, 2)),
                                                        np.zeros((0, 2)), np.zeros(0, dtype=int), np.zeros((0, 2)))
                    last[v] = frame
                disks, arrows, counter = panels[v]
                offsets = np.tile(FAR, (n, 1))
                offsets[frame.ids] = frame.position
                disks.set_offsets(offsets)
                blind = np.array([seen[v].get(i, np.inf) > frame.time for i in range(n)])
                inside = np.zeros(n, dtype=bool)
                inside[frame.ids] = True
                disks.set_facecolors(np.where(blind[:, None], [matplotlib.colors.to_rgb(BLIND)],
                                              [matplotlib.colors.to_rgb(SEES)]))
                searching = blind & inside
                heading = np.zeros((n, 2))
                heading[frame.ids] = frame.heading
                where = np.where(searching[:, None], offsets, FAR)
                arrows.set_offsets(where)
                arrows.set_UVC(np.where(searching, heading[:, 0], 0.0), np.where(searching, heading[:, 1], 0.0))
                counter.set_text(f"adentro: {inside.sum()}      sin ver la puerta: {searching.sum()}")
                inside_curve, searching_curve, a, b = curves[v]
                a.set_data(times[: k + 1], inside_curve[: k + 1])
                b.set_data(times[: k + 1], searching_curve[: k + 1])
            cursor.set_xdata([t, t])
            clock.set_text(f"t = {comma(t)} s   ({panic_text}d_vis = {comma(VISIBILITY)} m, "
                           f"N = {n}, semilla {SEED}; video a 15 veces el tiempo real)")
            figure.canvas.draw()
            writer.send(np.ascontiguousarray(np.asarray(figure.canvas.buffer_rgba())[:, :, :3]))
            while pending and t >= pending[0] - 1e-9:
                figure.savefig(OUT / f"{tag}_t{pending.pop(0):g}.png", dpi=110)
    finally:
        writer.close()
        plt.close(figure)
    print(f"{video}: {video.stat().st_size / 1e6:.1f} MB, {len(times)} cuadros")
    for run, name in zip(runs, chosen):
        print(f"{name}: salen {int(run.summary['exited'])}, quedan {int(run.summary['remaining'])}, "
              f"fin {run.summary['end_time']:.1f} s")


if __name__ == "__main__":
    main()
