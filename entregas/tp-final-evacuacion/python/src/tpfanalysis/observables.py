"""Observables de una corrida: curva de población, tiempo de evacuación, caudal y modos."""
from __future__ import annotations

import numpy as np

from .io import Run


def exit_times(run: Run) -> np.ndarray:
    return np.sort(run.exits[:, 0]) if len(run.exits) else np.zeros(0)


def population(run: Run, times: np.ndarray) -> np.ndarray:
    """Agentes adentro en cada instante: N menos los que salieron hasta t [T05, p. 21]."""
    return run.agents - np.searchsorted(exit_times(run), times, side="right")


def evacuation_time(run: Run) -> float:
    """Instante en que sale el último agente; NaN si la corrida no terminó (atasco o corte)."""
    return float(exit_times(run)[-1]) if run.finished and len(run.exits) else float("nan")


def last_exit(run: Run) -> float:
    t = exit_times(run)
    return float(t[-1]) if len(t) else float("nan")


def flow(run: Run, low: float = 0.1, high: float = 0.9) -> float:
    """Caudal medio [agentes/s] entre el low y el high de las salidas (tramo casi recto
    de la curva de población): (k_high - k_low) / (t_high - t_low)."""
    t = exit_times(run)
    if len(t) < 3:
        return float("nan")
    a = int(np.floor(low * (run.agents - 1)))
    b = int(np.ceil(high * (run.agents - 1)))
    b = min(b, len(t) - 1)
    if b <= a:
        return float("nan")
    return (b - a) / (t[b] - t[a])


def largest_gap(run: Run) -> float:
    """Mayor tiempo entre dos salidas consecutivas (duración del atasco más largo que se rompió)."""
    t = exit_times(run)
    return float(np.max(np.diff(t))) if len(t) > 1 else float("nan")


def mode_counts(run: Run, times: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Agentes adentro en EDMD y en TSDMD en cada instante, reconstruidos a partir de los
    cambios de modo y las salidas. Con un esquema puro, todos en su esquema."""
    n = run.agents
    if len(run.modes) == 0:
        inside = population(run, times)
        if run.scheme == "edmd":
            return inside, np.zeros_like(inside)
        return np.zeros_like(inside), inside
    events = [(t, 0, int(i), int(m)) for t, i, m in run.modes]
    events += [(t, 1, int(i), -1) for t, i in run.exits]
    events.sort()
    mode = np.full(n, -1)
    ed = ts = 0
    out_ed = np.zeros(len(times), dtype=int)
    out_ts = np.zeros(len(times), dtype=int)
    k = 0
    for idx, t in enumerate(times):
        while k < len(events) and events[k][0] <= t:
            _, kind, i, m = events[k]
            if mode[i] == 1:
                ed -= 1
            elif mode[i] == 0:
                ts -= 1
            if kind == 0:
                mode[i] = m
                if m == 1:
                    ed += 1
                else:
                    ts += 1
            else:
                mode[i] = -2  # salió
            k += 1
        out_ed[idx] = ed
        out_ts[idx] = ts
    return out_ed, out_ts


def summary_value(run: Run, key: str) -> float:
    return float(run.summary.get(key, float("nan")))


# --------------------------------------------------------------------------- TP final

def quantile_time(run: Run, fraction: float = 0.9) -> float:
    """Instante en que salió la fracción `fraction` de los agentes (t90 con 0,9): la salida
    número ceil(fraction N). NaN si no llegó a salir esa cantidad (atasco o corte)."""
    t = exit_times(run)
    k = int(np.ceil(fraction * run.agents - 1e-9))
    return float(t[k - 1]) if 1 <= k <= len(t) else float("nan")


def t90(run: Run) -> float:
    return quantile_time(run, 0.9)


def specific_flow(run: Run) -> float:
    """Caudal específico [agentes/(m s)]: pendiente del tramo casi recto de la curva de
    población (entre el 10 % y el 90 % de las salidas) dividida por el ancho de la puerta."""
    return flow(run) / float(run.params["door"])


def seen_times(run: Run) -> np.ndarray:
    return np.sort(run.seen[:, 0]) if len(run.seen) else np.zeros(0)


def unseen(run: Run, times: np.ndarray) -> np.ndarray:
    """Agentes que todavía no vieron la puerta en cada instante."""
    return run.agents - np.searchsorted(seen_times(run), times, side="right")


def search_time(run: Run, fraction: float = 0.9) -> float:
    """Tiempo de búsqueda: instante en que vio la puerta la fracción `fraction` de los
    agentes (la vista número ceil(fraction N)). NaN si no se llegó."""
    t = seen_times(run)
    k = int(np.ceil(fraction * run.agents - 1e-9))
    return float(t[k - 1]) if 1 <= k <= len(t) else float("nan")


def first_seen(run: Run) -> np.ndarray:
    """Instante en que cada agente vio la puerta (inf si nunca la vio)."""
    out = np.full(run.agents, np.inf)
    for t, i in run.seen:
        out[int(i)] = min(out[int(i)], t)
    return out


def polarization(path, run: Run, every: int = 1) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Polarización de los agentes que todavía no ven la puerta en cada cuadro, como en el
    TP2 pero con versores porque la rapidez no es constante: v_a = |sum v_i/|v_i|| / n.
    Devuelve los instantes, v_a (NaN sin agentes que buscan) y cuántos buscan."""
    from .io import iter_frames

    seen_at = first_seen(run)
    times, va, count = [], [], []
    for frame in iter_frames(path, every=every):
        blind = seen_at[frame.ids] > frame.time
        v = frame.velocity[blind]
        speed = np.linalg.norm(v, axis=1)
        v = v[speed > 1e-9] / speed[speed > 1e-9, None]
        times.append(frame.time)
        count.append(int(blind.sum()))
        va.append(float(np.linalg.norm(v.sum(axis=0)) / len(v)) if len(v) else float("nan"))
    return np.array(times), np.array(va), np.array(count)


def local_polarization(path, run: Run, radius: float | None = None, every: int = 1,
                       min_neighbours: int = 2) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Polarización local de los que todavía no ven la puerta (estudio 2). Para cada uno,
    |sum v_j/|v_j|| / n_i sobre los que también buscan a menos de `radius` (d_vis por
    defecto) de su centro, él incluido; después, el promedio sobre los que tienen al menos
    `min_neighbours` en esa cuenta (con uno solo daría 1 trivialmente). A diferencia de la
    global, da alto si la manada gira ordenada alrededor de la sala. Los que están quietos
    no cuentan. Devuelve los instantes, la polarización (NaN si nadie cuenta) y cuántos cuentan."""
    from .io import iter_frames

    if radius is None:
        radius = float(run.params["visibility"])
    seen_at = first_seen(run)
    times, phi, count = [], [], []
    for frame in iter_frames(path, every=every):
        blind = seen_at[frame.ids] > frame.time
        v = frame.velocity[blind]
        speed = np.linalg.norm(v, axis=1)
        moving = speed > 1e-9
        position = frame.position[blind][moving]
        unit = v[moving] / speed[moving, None]
        times.append(frame.time)
        if len(unit) == 0:
            phi.append(float("nan"))
            count.append(0)
            continue
        offset = position[:, None, :] - position[None, :, :]
        near = np.einsum("ijk,ijk->ij", offset, offset) < radius * radius
        n = near.sum(axis=1)
        local = np.linalg.norm(near.astype(float) @ unit, axis=1) / n
        counted = n >= min_neighbours
        phi.append(float(local[counted].mean()) if counted.any() else float("nan"))
        count.append(int(counted.sum()))
    return np.array(times), np.array(phi), np.array(count)
