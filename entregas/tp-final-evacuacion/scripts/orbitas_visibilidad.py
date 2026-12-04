"""Diagnóstico del estudio 3: por qué con d_vis = 1 m y eta = 0 la búsqueda es más lenta que
con eta = 0,4. Usa las corridas del estudio con la semilla 301 (cuadros cada 1 s):

- cuántos agentes nunca ven la puerta, y a qué distancia de las paredes andan (desde los
  500 s) comparados con los demás que buscan;
- qué fracción de los cuadros de los que buscan muestra a un agente sin otro a menos de
  0,3 m y con su borde a menos de 0,3 m de una pared, con d_vis = 1 m y con d_vis = 2 m;
- el paso por una pared del agente 27, segundo a segundo (1360 a 1375 s);
- las trayectorias de seis de los que nunca ven la puerta, en
  experiments/raw/visibilidad/diagnostico/orbitas.png.

Ver docs/decisiones.md (Estudio 3, piloto).
Uso: python scripts/orbitas_visibilidad.py
"""
from __future__ import annotations

import numpy as np

from run_visibilidad import FOLDER, path_of
from tpfanalysis import style
from tpfanalysis.io import iter_frames, read_run

SEED = 301
SIDE = 50.0
CLOSE = 0.3        # m: hueco borde-pared y borde-borde para "cerca"
SETTLED = 500.0    # s: desde acá se miran las distancias a las paredes
AGENT, WINDOW = 27, (1360.0, 1375.0)
OUT = FOLDER / "diagnostico" / "orbitas.png"


def wall_distance(position: np.ndarray) -> np.ndarray:
    x, y = position[:, 0], position[:, 1]
    return np.minimum.reduce([x, SIDE - x, y, SIDE - y])


def lone_close_fraction(visibility: float) -> float:
    """Fracción de los cuadros-agente de los que buscan en que el agente no tiene a otro a
    menos de CLOSE y su borde está a menos de CLOSE de una pared."""
    path = path_of(visibility, 0.0, SEED)
    run = read_run(path)
    seen = {int(i): t for t, i in run.seen}
    total = lone = 0
    for frame in iter_frames(path):
        radius = run.radius[frame.ids]
        searching = np.array([seen.get(int(i), np.inf) > frame.time for i in frame.ids])
        gap = wall_distance(frame.position) - radius
        for k in np.nonzero(searching)[0]:
            total += 1
            if gap[k] >= CLOSE:
                continue
            others = np.hypot(*(frame.position - frame.position[k]).T) - radius - radius[k]
            others[k] = np.inf
            lone += others.min() >= CLOSE
    return lone / total


def main() -> None:
    path = path_of(1.0, 0.0, SEED)
    run = read_run(path)
    seen = {int(i): t for t, i in run.seen}
    never: list[int] | None = None
    distances = {"nunca la ven": [], "la ven después": []}
    tracks: dict[int, list] = {}
    for frame in iter_frames(path):
        if never is None:
            never = sorted(set(int(i) for i in frame.ids) - set(seen))
        wall = wall_distance(frame.position)
        for k, i in enumerate(frame.ids):
            i = int(i)
            if i in never[:6]:
                tracks.setdefault(i, []).append((frame.time, *frame.position[k]))
            if i == AGENT and WINDOW[0] <= frame.time <= WINDOW[1]:
                vx, vy = frame.velocity[k]
                ex, ey = frame.heading[k]
                print(f"agente {AGENT}, t = {frame.time:5.0f} s: ({frame.position[k, 0]:5.2f}; {frame.position[k, 1]:5.2f}) m, "
                      f"v = ({vx:+.2f}; {vy:+.2f}) m/s, e a {np.degrees(np.arctan2(ey, ex)):+6.1f}°")
            if frame.time >= SETTLED and seen.get(i, np.inf) > frame.time:
                distances["nunca la ven" if i in never else "la ven después"].append(wall[k])
    print(f"d_vis = 1 m, eta = 0, semilla {SEED}: {len(never)} agentes nunca ven la puerta "
          f"(fin a los {run.summary['end_time']:.0f} s); radio del agente {AGENT}: {run.radius[AGENT]:.3f} m")
    bins = (0, 0.5, 1, 1.5, 2, 3, 5, 10, 25)
    print("distancia a la pared más cercana desde los 500 s (fracción de los cuadros):")
    print("  tramo (m)     " + "  ".join(f"{k:>14s}" for k in distances))
    histograms = {k: np.histogram(v, bins)[0] / len(v) for k, v in distances.items()}
    for j in range(len(bins) - 1):
        print(f"  [{bins[j]:4g}, {bins[j + 1]:4g})  " + "  ".join(f"{h[j]:14.3f}" for h in histograms.values()))
    for visibility in (1.0, 2.0):
        print(f"d_vis = {visibility:g} m: agente solo con el borde a menos de {CLOSE} m de una pared en el "
              f"{100 * lone_close_fraction(visibility):.2f} % de los cuadros de los que buscan")

    import matplotlib.pyplot as plt
    figure, axes = plt.subplots(2, 3, figsize=(16, 11.5), gridspec_kw={"hspace": 0.4, "wspace": 0.35})
    for axis, (agent, track) in zip(axes.flat, tracks.items()):
        data = np.array(track)
        for (start, stop), color in (((1000, 1400), style.BLUE), ((5000, 5400), style.ORANGE)):
            window = (data[:, 0] >= start) & (data[:, 0] < stop)
            axis.plot(data[window, 1], data[window, 2], color=color, linewidth=1.2,
                      label=f"{start}–{stop} s".replace(".", ","))
        axis.add_patch(plt.Rectangle((0, 0), SIDE, SIDE, fill=False, edgecolor=style.MUTED))
        axis.add_patch(plt.Circle((25, 0), 1.0, color="red", alpha=0.25))
        axis.plot([24.6, 25.4], [0, 0], color="red", linewidth=4)
        axis.set_aspect("equal")
        axis.set_xlim(-1, 51)
        axis.set_ylim(-1, 51)
        axis.set_title(f"agente {agent}", fontsize=16)
        axis.set_xlabel("x (m)")
        axis.set_ylabel("y (m)")
    axes.flat[0].legend(fontsize=12, loc="center")
    style.save(figure, OUT)
    print(f"trayectorias en {OUT}")


if __name__ == "__main__":
    main()
