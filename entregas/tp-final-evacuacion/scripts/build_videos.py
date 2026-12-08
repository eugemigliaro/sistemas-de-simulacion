#!/usr/bin/env python3
"""Animaciones de la presentación: MP4 en presentacion/videos y su fotograma (anim-*.png)
en presentacion/figuras [GPRES 2.4.8 y p. 3]. Lee las corridas de experiments/raw/animaciones
(run_animaciones.py); se omite cada una que falte o no haya terminado.

Uso: python scripts/build_videos.py [a0 a1000 a2000 eta0 eta04 eta1 dvis1 dvis5 dvis56]
"""
from __future__ import annotations

import sys

from common import ROOT, complete
from run_animaciones import path_of
from tpfanalysis.animation import animate

FIGURES = ROOT / "presentacion" / "figuras"
VIDEOS = ROOT / "presentacion" / "videos"
ANIMATIONS = {
    # Sin título adentro de la animación [GPRES 1.7]: el parámetro que se varía, las
    # condiciones y la velocidad de reproducción van al costado, en la diapositiva.
    "a0": dict(color="speed", poster_time=240.0, zoom=None),
    "a1000": dict(color="speed", poster_time=90.0, zoom=None),
    "a2000": dict(color="speed", poster_time=60.0, zoom=None),
    "eta0": dict(color="seen", poster_time=90.0, zoom=None),
    "eta04": dict(color="seen", poster_time=90.0, zoom=None),
    "eta1": dict(color="seen", poster_time=200.0, zoom=None),
    "dvis1": dict(color="seen", poster_time=200.0, zoom=None),
    "dvis5": dict(color="seen", poster_time=90.0, zoom=None),
    "dvis56": dict(color="seen", poster_time=60.0, zoom=None),
}


def main() -> None:
    names = sys.argv[1:] or list(ANIMATIONS)
    VIDEOS.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    for name in names:
        path = path_of(name)
        if not complete(path):
            print(f"falta {path.name}: se omite la animación {name}")
            continue
        animate(path, VIDEOS / f"{name}.mp4", fps=30, poster=FIGURES / f"anim-{name}.png",
                **ANIMATIONS[name])
        print(f"{name}: {(VIDEOS / f'{name}.mp4').stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
