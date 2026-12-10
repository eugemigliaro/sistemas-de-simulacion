"""Animación explicativa de la diapositiva del modelo: cómo elige su dirección deseada un agente
que todavía no vio la salida. Es un esquema, no una corrida del motor, y sigue el orden del
motor (cpp/src/navigation.cpp):

1. Manada: promedio de los versores de las velocidades de los que ve a menos de d_vis, él
   incluido (herd_vicsek), más un giro al azar uniforme en [-eta*pi, eta*pi] (rotate_noise).
2. Paredes: si ve una pared, la dirección más cercana sin componente hacia ella; en una
   esquina, la que se aleja de las dos (avoid_walls).
3. Salida: cuando la puerta queda a menos de d_vis, va hacia ella y no la olvida (update_sight).

Dos flechas sobre el agente: la azul es la dirección deseada e_i, que cambia de golpe en cada
decisión; la gris, la velocidad, que no gira de golpe sino que se relaja hacia v_d e_i con la
ecuación del modelo sin las fuerzas, dv/dt = (v_d e_i - v)/tau, con v_d = 1,5 m/s y tau = 0,5 s
(una unidad de la escena es 1 m y el video corre en tiempo real). Simplificación: el motor apunta
al punto más cercano del 60 % central de la puerta y la fuerza de la pared lo separa del marco;
el esquema no tiene fuerzas y apunta al centro de la puerta, para no rozar el marco.

Fondo blanco y colores de las diapositivas y de las animaciones de los estudios: azul, todavía
busca; naranja, ya vio la salida. Sin textos explicativos adentro [GPRES 1.7]: las tres reglas
están escritas al costado, en la diapositiva, y el número de la esquina dice cuál se muestra.

Uso (desde entregas/tp-final-evacuacion): make videos, o
  manim -r 1440,1080 --fps 30 presentacion/manim/navegacion.py Navegacion
"""
from __future__ import annotations

import numpy as np
from manim import (RIGHT, UP, Arrow, Circle, Create, DashedVMobject, Dot, FadeIn, FadeOut, Line, MathTex,
                   Scene, Sector, Text, Transform, UpdateFromAlphaFunc, VGroup, ValueTracker,
                   always_redraw, config, linear, rate_functions)

config.background_color = "#ffffff"
config.frame_height = 8.0
config.frame_width = 8.0 * 4 / 3

SEARCHING = "#2a78d6"   # todavía busca
SAW = "#eb6834"         # ya vio la salida
DIRECTION = "#005b91"   # dirección deseada (azul de la presentación)
NOISE = "#d35c20"       # ruido (naranja de acento de la presentación)
INK, MUTED, FORBIDDEN = "#0b0b0b", "#9a9893", "#f3c9b5"

RADIUS = 0.21           # agente
VISIBILITY = 1.9        # d_vis del esquema
WALL_X, FLOOR_Y = -4.9, -3.0
DOOR = (2.4, 3.3)       # hueco de la puerta en el piso
V_LEN, E_LEN = 0.9, 1.4  # flechas de velocidad (con rapidez v_d) y de dirección deseada
DESIRED_SPEED, TAU = 1.5, 0.5  # v_d (m/s) y tau (s) del modelo
STEP = 1 / 600          # paso de integración de la trayectoria del esquema (s)


def unit(angle: float) -> np.ndarray:
    return np.array([np.cos(np.radians(angle)), np.sin(np.radians(angle)), 0.0])


def angle_of(v: np.ndarray) -> float:
    return float(np.degrees(np.arctan2(v[1], v[0])))


def arrow(start: np.ndarray, direction: np.ndarray, length: float, color: str, width: float = 7) -> Arrow:
    return Arrow(start, start + length * direction, buff=0, color=color, stroke_width=width,
                 max_tip_length_to_length_ratio=0.3, max_stroke_width_to_length_ratio=12)


def velocity_arrow(start: np.ndarray, velocity: np.ndarray) -> Arrow:
    """Flecha gris de la velocidad: largo V_LEN cuando la rapidez es v_d."""
    speed = float(np.linalg.norm(velocity))
    return arrow(start, velocity / speed, V_LEN * speed / DESIRED_SPEED, MUTED, 6)


def trajectory(position: np.ndarray, velocity: np.ndarray, desired, stop):
    """Integra dv/dt = (v_d e - v)/tau, dx/dt = v hasta que stop(x) sea cierto. desired(x) da e.
    Devuelve las muestras (x, v, e) y la duración en segundos."""
    x, v = position.copy(), velocity.copy()
    samples = [(x.copy(), v.copy(), desired(x))]
    while not stop(x):
        e = desired(x)
        v = v + STEP * (DESIRED_SPEED * e - v) / TAU
        x = x + STEP * v
        samples.append((x.copy(), v.copy(), e))
    return samples, STEP * (len(samples) - 1)


class Navegacion(Scene):
    def step(self, number: int) -> None:
        badge = VGroup(Circle(radius=0.32, color=DIRECTION, fill_color=DIRECTION, fill_opacity=1),
                       Text(str(number), font_size=30, color="#ffffff", weight="BOLD"))
        badge.move_to(np.array([-4.3, 3.55, 0]))
        if self.badge is None:
            self.play(FadeIn(badge), run_time=0.4)
        else:
            self.play(Transform(self.badge, badge), run_time=0.4)
            return
        self.badge = badge

    def construct(self) -> None:
        self.badge = None
        walls = VGroup(Line([WALL_X, FLOOR_Y, 0], [WALL_X, 3.9, 0]),
                       Line([WALL_X, FLOOR_Y, 0], [DOOR[0], FLOOR_Y, 0]),
                       Line([DOOR[1], FLOOR_Y, 0], [5.4, FLOOR_Y, 0])).set_stroke(INK, 6)
        exit_label = Text("salida", font_size=30, color=MUTED).move_to(np.array([DOOR[1] + 0.85, FLOOR_Y - 0.35, 0]))
        self.add(walls, exit_label)

        # 1. Manada -----------------------------------------------------------------------
        self.step(1)
        center = np.array([-0.3, 1.2, 0])
        neighbors = [((1.15, 0.65), 205), ((-1.0, 0.7), 230), ((0.65, -1.15), 190), ((-0.85, -0.95), 245),
                     ((0.1, 1.4), 215)]
        far = [((3.1, 0.4), 70), ((2.2, 2.2), 110), ((-3.0, 2.2), 20), ((-2.6, -1.9), 330), ((2.7, -1.7), 140)]
        own = 235
        me = Dot(center, radius=RADIUS, color=SEARCHING)
        me_v = arrow(center, unit(own), V_LEN, MUTED, 6)
        near_dots, near_v, far_dots, far_v = VGroup(), VGroup(), VGroup(), VGroup()
        for (dx, dy), a in neighbors:
            p = center + np.array([dx, dy, 0])
            near_dots.add(Dot(p, radius=RADIUS, color=SEARCHING))
            near_v.add(arrow(p, unit(a), V_LEN, MUTED, 6))
        for (dx, dy), a in far:
            p = center + np.array([dx, dy, 0])
            far_dots.add(Dot(p, radius=RADIUS, color=SEARCHING))
            far_v.add(arrow(p, unit(a), V_LEN, MUTED, 6))
        self.play(FadeIn(near_dots, near_v, far_dots, far_v, me, me_v), run_time=0.8)

        ring = DashedVMobject(Circle(radius=VISIBILITY, color=DIRECTION, stroke_width=3), num_dashes=48)
        ring.move_to(center)
        reach = Line(center, center + VISIBILITY * unit(-35), color=DIRECTION, stroke_width=3)
        reach_label = MathTex(r"d_{\mathrm{vis}}", color=DIRECTION, font_size=40).next_to(
            reach.get_center(), UP + RIGHT, buff=0.05)
        self.play(Create(ring), Create(reach), FadeIn(reach_label), run_time=1.0)
        self.play(far_dots.animate.set_opacity(0.18), far_v.animate.set_opacity(0.18), run_time=0.7)
        self.wait(0.5)

        # Los versores de los que ve, él incluido, se llevan al centro y se promedian.
        angles = [a for _, a in neighbors] + [own]
        copies = VGroup(*[v.copy() for v in list(near_v) + [me_v]])
        self.add(copies)
        self.play(Transform(copies, VGroup(*[arrow(center, unit(a), 1.1, SEARCHING, 5) for a in angles])),
                  run_time=1.2)
        mean = sum(unit(a) for a in angles)
        mean_angle = angle_of(mean)
        average = arrow(center, unit(mean_angle), E_LEN, DIRECTION, 10)
        self.play(Transform(copies, average), run_time=1.0)
        self.wait(1.0)

        # Ruido: giro uniforme en [-eta pi, eta pi] (eta = 0,25 en el esquema).
        half = 0.25 * 180
        wedge = Sector(radius=1.5, start_angle=np.radians(mean_angle - half), angle=np.radians(2 * half),
                       color=NOISE, fill_opacity=0.22, stroke_width=0).move_arc_center_to(center)
        eta = MathTex(r"\eta", color=NOISE, font_size=44).move_to(center + 1.8 * unit(mean_angle + half + 12))
        self.play(FadeIn(wedge), FadeIn(eta), run_time=0.6)
        turn = ValueTracker(0.0)
        needle = always_redraw(lambda: arrow(center, unit(mean_angle + turn.get_value()), E_LEN, NOISE, 9))
        self.add(needle)
        for target in (-0.8 * half, 0.6 * half, -0.35 * half):
            self.play(turn.animate.set_value(target), run_time=0.35, rate_func=rate_functions.smooth)
        heading = mean_angle - 0.35 * half
        self.wait(1.0)
        self.remove(needle)
        e = arrow(center, unit(heading), E_LEN, DIRECTION, 10)
        self.add(e)
        self.add(me_v)  # la velocidad propia, encima de la dirección deseada
        self.play(FadeOut(copies, wedge, eta, near_dots, near_v, far_dots, far_v, reach, reach_label),
                  run_time=0.8)

        # 2. Paredes ----------------------------------------------------------------------
        self.step(2)
        velocity = DESIRED_SPEED * unit(own)

        def follow(samples, duration, color=DIRECTION, fade_below=None, with_ring=True):
            """Mueve al agente por la trayectoria: e cambia de golpe, la velocidad gira de a poco.
            Con fade_below, se desvanece al cruzar esa altura (ya salió)."""
            last = len(samples) - 1

            def update(group, alpha):
                x, v, d = samples[min(int(round(alpha * last)), last)]
                me.move_to(x)
                if with_ring:
                    ring.move_to(x)
                e.become(arrow(x, d, E_LEN, color, 10))
                me_v.become(velocity_arrow(x, v))
                if fade_below is not None:
                    opacity = float(np.clip((x[1] - fade_below + 0.7) / 0.7, 0.0, 1.0))
                    for mob in (me, e, me_v):
                        mob.set_opacity(opacity)

            moving = VGroup(me, ring, e, me_v) if with_ring else VGroup(me, e, me_v)
            self.play(UpdateFromAlphaFunc(moving, update), run_time=duration, rate_func=linear)
            return samples[-1][0], samples[-1][1]

        def forbidden(center_point: np.ndarray, normal: np.ndarray) -> Sector:
            """Medio disco de las direcciones con componente hacia la pared (normal: de la pared al agente)."""
            return Sector(radius=VISIBILITY, start_angle=np.radians(angle_of(-normal) - 90), angle=np.pi,
                          color=FORBIDDEN, fill_opacity=0.55, stroke_width=0).move_arc_center_to(center_point)

        # Tramo 1: sigue su dirección deseada hasta que la pared izquierda entra en d_vis.
        samples, duration = trajectory(center, velocity, lambda x: unit(heading),
                                       lambda x: x[0] - WALL_X <= VISIBILITY)
        first, velocity = follow(samples, duration)
        left_seen = Line([WALL_X, first[1] - 1.2, 0], [WALL_X, first[1] + 1.2, 0]).set_stroke(NOISE, 10)
        shade = forbidden(first, RIGHT)
        self.bring_to_back(shade)
        self.play(FadeIn(shade), Create(left_seen), run_time=0.6)
        self.play(Transform(e, arrow(first, unit(-90), E_LEN, DIRECTION, 10)), run_time=0.8)
        self.wait(1.0)
        self.play(FadeOut(shade), FadeOut(left_seen), run_time=0.3)

        # Tramo 2: baja, girando de a poco, hasta que el piso también entra en d_vis (esquina).
        samples, duration = trajectory(first, velocity, lambda x: unit(-90),
                                       lambda x: x[1] - FLOOR_Y <= VISIBILITY)
        second, velocity = follow(samples, duration)
        corner = VGroup(forbidden(second, RIGHT), forbidden(second, UP))
        seen_walls = VGroup(Line([WALL_X, FLOOR_Y, 0], [WALL_X, second[1] + 1.2, 0]),
                            Line([WALL_X, FLOOR_Y, 0], [second[0] + 1.3, FLOOR_Y, 0])).set_stroke(NOISE, 10)
        self.bring_to_back(corner)
        self.play(FadeIn(corner), Create(seen_walls), run_time=0.6)
        self.play(Transform(e, arrow(second, RIGHT, E_LEN, DIRECTION, 10)), run_time=0.8)
        self.wait(1.0)
        self.play(FadeOut(corner), FadeOut(seen_walls), run_time=0.3)

        # Tramo 3: sigue el piso hasta que la puerta entra en d_vis.
        door_center = np.array([(DOOR[0] + DOOR[1]) / 2, FLOOR_Y, 0])

        def door_distance(x: np.ndarray) -> float:
            return float(np.hypot(x[0] - np.clip(x[0], DOOR[0], DOOR[1]), x[1] - FLOOR_Y))

        samples, duration = trajectory(second, velocity, lambda x: unit(0),
                                       lambda x: door_distance(x) <= VISIBILITY)
        third, velocity = follow(samples, duration)

        # 3. Salida -----------------------------------------------------------------------
        self.step(3)
        door_mark = Line([DOOR[0], FLOOR_Y, 0], [DOOR[1], FLOOR_Y, 0]).set_stroke(SAW, 10)

        def towards_door(x: np.ndarray) -> np.ndarray:
            """Hacia el centro de la puerta; ya afuera, hacia abajo (se aleja de la puerta)."""
            if x[1] < FLOOR_Y:
                return unit(-90)
            d = door_center - x
            return d / np.linalg.norm(d)

        self.play(Create(door_mark), me.animate.set_color(SAW), FadeOut(ring),
                  Transform(e, arrow(third, towards_door(third), E_LEN, SAW, 10)), run_time=0.8)
        self.wait(0.5)
        samples, duration = trajectory(third, velocity, towards_door, lambda x: x[1] < FLOOR_Y - 0.7)
        follow(samples, duration, color=SAW, fade_below=FLOOR_Y, with_ring=False)
        self.wait(1.0)
