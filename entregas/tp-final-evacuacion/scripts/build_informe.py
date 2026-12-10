#!/usr/bin/env python3
"""Arma el esqueleto del informe (docx) con las figuras, las ecuaciones y las tablas en su lugar.
El texto lo redacta el grupo en Google Docs: cada viñeta "Párrafo:" dice qué va en ese párrafo
y se reemplaza por el párrafo redactado.

La portada, el índice, los estilos y el pie con el número de página salen de
informe/plantilla.docx (el esqueleto original de Franco, del 10/12). Las ecuaciones y los
esquemas se compilan con LaTeX (tectonic) y se insertan como imágenes, para que se vean igual
en Word y en Google Docs. Las figuras de resultados son las de la presentación
(build_figures.py), pasadas a PNG a 300 ppp; los fotogramas, los de las animaciones.

El punto extra (TP5) no va en el informe (decisión del usuario, 10/12).

Uso: python scripts/build_informe.py
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image, ImageDraw, ImageFont

from build_presentation import tectonic
from common import ROOT

FOLDER = ROOT / "informe"
TEMPLATE = FOLDER / "plantilla.docx"
OUTPUT = FOLDER / "SdS_TPF_2026Q2G07CS_Informe_esqueleto.docx"
BUILD = FOLDER / ".build"
FIGURES = ROOT / "presentacion" / "figuras"
VIDEOS = ROOT / "presentacion" / "videos"
LINKS = json.loads((ROOT / "presentacion" / "enlaces.json").read_text())
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
TEXT_WIDTH = 9072      # ancho útil de la página en twips (A4 con márgenes de 2,5 cm)
EMU_CM = 360000

# --------------------------------------------------------------------------- ecuaciones
EQUATIONS = {
    "sfm": r"m_i \frac{d\mathbf{v}_i}{dt} = m_i\,\frac{v_d\,\mathbf{e}_i-\mathbf{v}_i}{\tau}"
           r" + \sum_{j\neq i}\mathbf{f}_{ij} + \sum_{W}\mathbf{f}_{iW}",
    "fij": r"\mathbf{f}_{ij} = A\,e^{(r_{ij}-d_{ij})/B}\,\mathbf{n}_{ij} + k\,g(r_{ij}-d_{ij})\,\mathbf{n}_{ij}"
           r" + \kappa\,g(r_{ij}-d_{ij})\,\Delta v^{t}_{ji}\,\mathbf{t}_{ij}",
    "fiw": r"\mathbf{f}_{iW} = \left[A\,e^{(r_i-d_{iW})/B} + k\,g(r_i-d_{iW})\right]\mathbf{n}_{iW}"
           r" - \kappa\,g(r_i-d_{iW})\,(\mathbf{v}_i\cdot\mathbf{t}_{iW})\,\mathbf{t}_{iW}",
    "vicsek": r"\mathbf{e}_i \leftarrow \mathcal{R}_\eta\!\left[\frac{\sum_j \hat{\mathbf{v}}_j}"
              r"{\bigl|\sum_j \hat{\mathbf{v}}_j\bigr|}\right]",
    "t90": r"t_{90} = t_{(\lceil 0{,}9\,N\rceil)}",
    "caudal": r"\frac{J}{d} = \frac{k_{90}-k_{10}}{d\,\bigl(t_{(k_{90})}-t_{(k_{10})}\bigr)}",
    "tb": r"s(t_{\mathrm{b}}) = 0{,}1",
    "phi": r"\varphi_i = \frac{1}{n_i}\Bigl|\sum_j \hat{\mathbf{v}}_j\Bigr|, \qquad"
           r" \varphi(t) = \langle \varphi_i \rangle_i",
    "media": r"\bar{x} = \frac{1}{M}\sum_{m=1}^{M} x_m, \qquad"
             r" \sigma_x = \sqrt{\frac{1}{M-1}\sum_{m=1}^{M}\left(x_m-\bar{x}\right)^2}",
    "pareada": r"\overline{\Delta x} \pm t_{0{,}975;\,M-1}\,\frac{\sigma_{\Delta x}}{\sqrt{M}}, \qquad"
               r" \Delta x_m = x_m - x_m^{\mathrm{ref}}",
}

# --------------------------------------------------------------------------- esquemas (TikZ)
SCHEMES = {
    "motor": r"""
\begin{tikzpicture}[node distance=6mm and 6mm]
  \node[caja] (ini) {posiciones y\\radios al azar};
  \node[caja,right=of ini] (dir) {dirección deseada $\mathbf{e}_i$\\salida, manada\\y paredes};
  \node[caja,right=of dir] (fuerzas) {fuerzas\\deseo, social, contacto\\(celdas, corte en 1 m)};
  \node[caja,right=of fuerzas] (beeman) {Beeman\\predictor-corrector\\paso $\Delta t$};
  \node[caja,below=12mm of fuerzas] (sale) {salen los que cruzan la salida\\se escribe el estado};
  \draw[flecha] (ini) -- (dir);
  \draw[flecha] (dir) -- (fuerzas);
  \draw[flecha] (fuerzas) -- (beeman);
  \draw[flecha] (beeman.south) |- (sale.east);
  \draw[flecha] (sale.west) -| (dir.south);
  \node[font=\small,text=gris,below=3mm of sale] {hasta que salen todos, se traba o $t = t_{\max}$};
\end{tikzpicture}""",
    "sistema": r"""
\begin{tikzpicture}[scale=.11]
  \draw[line width=1.4pt] (0,0) -- (24.4,0); \draw[line width=1.4pt] (25.6,0) -- (50,0);
  \draw[line width=1.4pt] (0,0) -- (0,50) -- (50,50) -- (50,0);
  \foreach \x/\y in {8/40,15/33,30/42,41/30,22/24,36/15,10/14,44/45,27/36,5/27,47/8,18/6} {\fill[busca] (\x,\y) circle (1.0);}
  \foreach \x/\y in {23.2/1.4,25/1.6,26.8/1.4,24.1/3.2,25.9/3.2,22.4/3.4,27.6/3.4,25/4.9} {\fill[sale] (\x,\y) circle (1.0);}
  \draw[<->,thin] (0,54) -- (50,54) node[midway,above,font=\small] {$L = 50$ m};
  \draw[<->,thin] (-4,0) -- (-4,50) node[midway,left,font=\small] {$L$};
  \draw[->,accent,thick] (38,-5) node[right,font=\small] {$d = 0{,}8$ m} -- (26,-0.8);
  \draw[dashed,busca] (15,33) circle (10);
  \draw[busca] (15,33) -- (22.07,40.07) node[midway,above,sloped,font=\small,black] {$d_{\mathrm{vis}}$};
\end{tikzpicture}""",
}

PREAMBLE = r"""\documentclass[11pt,multi=pieza,border=%s]{standalone}
\usepackage{newtxtext,newtxmath}
\usepackage{amsmath,xcolor,tikz}
\usetikzlibrary{arrows.meta,positioning}
\definecolor{itbablue}{RGB}{0,91,145}
\definecolor{accent}{RGB}{211,92,32}
\definecolor{busca}{HTML}{2A78D6}
\definecolor{sale}{HTML}{EB6834}
\definecolor{gris}{HTML}{6F6E6A}
\tikzset{
  flecha/.style={-{Stealth[length=5pt]},thick,itbablue},
  caja/.style={draw=itbablue,thick,rounded corners=3pt,fill=itbablue!8,align=center,font=\small,inner sep=5pt},
}
\newenvironment{pieza}{}{}
\begin{document}
"""


def latex_pages(name: str, pieces: list[str], border: str, dpi: int) -> list[tuple[Path, float, float]]:
    """Compila un standalone con una página por pieza; devuelve (png, ancho, alto en pt) por página."""
    folder = BUILD / name
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    source = PREAMBLE % border + "".join(f"\\begin{{pieza}}{p}\\end{{pieza}}\n" for p in pieces) + "\\end{document}\n"
    (folder / f"{name}.tex").write_text(source)
    result = subprocess.run([tectonic(), f"{name}.tex"], cwd=folder, capture_output=True, text=True)
    if result.returncode != 0:
        raise SystemExit(result.stderr[-3000:])
    pdf = folder / f"{name}.pdf"
    subprocess.run(["pdftoppm", "-png", "-r", str(dpi), str(pdf), str(folder / "p")], check=True)
    info = subprocess.run(["pdfinfo", "-f", "1", "-l", str(len(pieces)), str(pdf)], capture_output=True, text=True).stdout
    sizes = [tuple(map(float, m)) for m in re.findall(r"Page\s+\d+ size:\s+([\d.]+) x ([\d.]+) pts", info)]
    pngs = sorted(folder.glob("p-*.png"))
    return [(png, w, h) for png, (w, h) in zip(pngs, sizes)]


# --------------------------------------------------------------------------- figuras
def pdf_png(name: str) -> Path:
    out = BUILD / "figuras" / name
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["pdftoppm", "-png", "-r", "300", "-singlefile", str(FIGURES / f"{name}.pdf"), str(out)], check=True)
    return out.with_suffix(".png")


def row(images: list[Image.Image], name: str, gap: int = 36, labels: bool = True) -> Path:
    """Imágenes en fila, con la misma altura, y (a), (b), (c) debajo."""
    height = min(im.height for im in images)
    images = [im.resize((round(im.width * height / im.height), height)) for im in images]
    size = round(0.06 * height)
    band = round(2.0 * size) if labels else 0
    width = sum(im.width for im in images) + gap * (len(images) - 1)
    canvas = Image.new("RGB", (width, height + band), "white")
    draw, font = ImageDraw.Draw(canvas), ImageFont.truetype(SERIF, size)
    x = 0
    for k, im in enumerate(images):
        canvas.paste(im, (x, 0))
        if labels:
            text = f"({'abc'[k]})"
            w = draw.textlength(text, font=font)
            draw.text((x + (im.width - w) / 2, height + 0.4 * size), text, fill="black", font=font)
        x += im.width + gap
    out = BUILD / "figuras" / f"{name}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out)
    return out


def video_frame(seconds: float) -> Image.Image:
    out = BUILD / "figuras" / f"navegacion-{seconds:g}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{seconds}", "-i", str(VIDEOS / "navegacion.mp4"),
                    "-frames:v", "1", str(out)], check=True)
    return Image.open(out).convert("RGB")


def posters(*names: str) -> Path:
    return row([Image.open(FIGURES / f"anim-{n}.png").convert("RGB") for n in names], "anim-" + "-".join(names))


def link(name: str) -> tuple[str, str]:
    return ("link", LINKS[name])


def build_figures() -> dict:
    """clave -> (png, ancho en cm, leyenda). La leyenda es una lista de textos con marcas y enlaces."""
    nav = row([video_frame(8.2), video_frame(17.8), video_frame(23.6)], "navegacion")
    motor, sistema = (png for png, _, _ in latex_pages("esquemas", list(SCHEMES.values()), "4pt", 300))
    validacion = row([Image.open(pdf_png("dt-validacion")).convert("RGB"),
                      Image.open(pdf_png("corte-validacion")).convert("RGB")], "validacion", gap=60)
    fixed = "*N* = 500 y *A* = 1000 N"
    return {
        "navegacion": (nav, 16.0, [
            "Reglas de la dirección deseada, en fotogramas de la animación explicativa. Flechas grises: velocidades; "
            "flecha azul: dirección deseada **e**~i~ del agente del centro. (a) Manada: promedio de los versores de "
            "las velocidades de los agentes a menos de *d*~vis~ (círculo de trazos), él incluido, más un giro al azar "
            "dentro del sector naranja (Ec. ({eq:vicsek})). (b) Paredes: en una esquina, la única dirección sin "
            "componente hacia las paredes visibles (en naranja) se aleja de las dos; las zonas sombreadas son las "
            "direcciones prohibidas. La velocidad todavía no giró: se relaja hacia *v*~d~ **e**~i~ según la "
            "Ec. ({eq:sfm}). (c) Salida: a menos de *d*~vis~, el agente (naranja) se dirige a ella. Animación: ",
            link("navegacion"), "."]),
        "motor": (motor, 15.5, [
            "Diagrama de flujo del motor de simulación. Cada paso Δ*t* se actualiza la dirección deseada (la "
            "manada, cada Δ*t*~d~), se calculan las fuerzas y se integra; el motor solo escribe el estado."]),
        "sistema": (sistema, 7.5, [
            "Esquema del sistema (sin escala): sala cuadrada de lado *L* con una salida de ancho *d* centrada en una "
            "pared. Azul: agentes que todavía buscan la salida; naranja: agentes que ya la vieron. El círculo de "
            "trazos marca la distancia de visibilidad *d*~vis~ de un agente."]),
        "anim-a": (posters("a0", "a1000", "a2000"), 16.0, [
            "Fotogramas de una realización con (a) *A* = 0, a los 240 s; (b) *A* = 1000 N, a los 90 s, y (c) "
            "*A* = 2000 N, a los 60 s, con *N* = 500 y todos los agentes viendo la salida desde el inicio. El color "
            "es la rapidez; debajo de cada fotograma, el tiempo y los agentes adentro. Animaciones: (a) ",
            link("a0"), ", (b) ", link("a1000"), " y (c) ", link("a2000"), "."]),
        "poblacion-a": (pdf_png("poblacion-a"), 11.0, [
            "Agentes adentro en función del tiempo para *A* = 0 y *A* = 2000 N, con *N* = 500 y todos viendo la "
            "salida. Cada curva es una realización (10 por valor de *A*). La línea punteada marca 0,1 *N*: donde la "
            "cruza cada curva se lee *t*~90~."]),
        "caudal-a": (pdf_png("caudal-a"), 11.0, [
            "Caudal específico *J*/*d* (arriba) y tiempo de evacuación *t*~90~ (abajo) en función de la intensidad "
            "de la fuerza social *A*, con *N* = 500 y todos viendo la salida. Media y desvío estándar sobre las "
            "realizaciones que llegan al 90 % de las salidas. Banda: rango experimental en condiciones normales [4]."]),
        "caudal-n": (pdf_png("caudal-n"), 11.0, [
            "Caudal específico *J*/*d* en función de la cantidad de agentes *N*, con *A* = 1000 N y todos viendo la "
            "salida. Media y desvío estándar sobre 10 realizaciones. Banda: rango experimental [4]."]),
        "anim-eta": (posters("eta0", "eta04", "eta1"), 16.0, [
            "Fotogramas con (a) η = 0 y (b) η = 0,4, a los 90 s, y (c) η = 1, a los 200 s, con *d*~vis~ = 7 m, "
            f"{fixed}. Azul: buscan la salida; naranja: ya la vieron. Animaciones: (a) ",
            link("eta0"), ", (b) ", link("eta04"), " y (c) ", link("eta1"), "."]),
        "manada-tiempo": (pdf_png("manada-tiempo"), 16.0, [
            "Fracción de agentes que todavía no vio la salida, *s*(*t*) (izquierda), y polarización local de los "
            "que buscan, φ(*t*) (derecha), en función del tiempo, para η = 0; 0,4 y 1, con *d*~vis~ = 7 m, "
            f"{fixed}. Cada curva es una realización (10 por valor de η). A la izquierda, *t*~b~ se lee donde cada "
            "curva cruza 0,1. A la derecha, cada curva termina cuando la mitad de los agentes ya vio la salida, y la "
            "línea punteada marca el fin del transitorio, a los 20 s."]),
        "t90-eta": (pdf_png("t90-eta"), 11.0, [
            "Tiempo de búsqueda *t*~b~ y tiempo de evacuación *t*~90~ en función del ruido de la manada η, con "
            f"*d*~vis~ = 7 m, {fixed}. Media y desvío estándar sobre las realizaciones que llegan al 90 % de las "
            "salidas: 10 por punto, salvo con η = 1 (7)."]),
        "polarizacion": (pdf_png("polarizacion-barrido"), 11.0, [
            "Polarización local media en el estacionario en función de η, con *d*~vis~ = 7 m, "
            f"{fixed}. Media y desvío estándar sobre 10 realizaciones, salvo con η = 0 (9: en una, la mitad de "
            "los agentes vio la salida antes de los 20 s y la ventana queda vacía)."]),
        "diferencia-eta": (pdf_png("diferencia-eta"), 11.0, [
            "Diferencia pareada de *t*~90~ respecto del caso en que todos ven la salida desde el inicio, con la "
            f"misma condición inicial, en función de η, con *d*~vis~ = 7 m, {fixed}. Media e intervalo del 95 % "
            "(Ec. ({eq:pareada})). Por debajo de 0, la evacuación es más rápida que si todos vieran la salida."]),
        "anim-dvis": (posters("dvis1", "dvis5", "dvis56"), 16.0, [
            "Fotogramas con (a) *d*~vis~ = 1 m, a los 200 s; (b) *d*~vis~ = 5 m, a los 90 s, y (c) *d*~vis~ = 56 m, "
            f"a los 60 s, con η = 0, {fixed}. Colores como en la Fig. {{fig:anim-eta}}. Animaciones: (a) ",
            link("dvis1"), ", (b) ", link("dvis5"), " y (c) ", link("dvis56"), "."]),
        "visibilidad-tiempo": (pdf_png("visibilidad-tiempo"), 16.0, [
            "Fracción de agentes adentro (línea llena) y fracción que todavía no vio la salida (trazos) en función "
            f"del tiempo, para *d*~vis~ = 1, 5 y 56 m, con η = 0, {fixed}. Promedio sobre 10 realizaciones. La "
            "zona sombreada son los agentes que ya vieron la salida y siguen adentro."]),
        "cruce-dvis": (pdf_png("cruce-dvis"), 14.0, [
            "Tiempo de búsqueda *t*~b~ y tiempo de evacuación *t*~90~ en función de la distancia de visibilidad "
            f"*d*~vis~, con η = 0 (izquierda) y η = 0,4 (derecha), {fixed}. Media y desvío estándar sobre 10 "
            "realizaciones. Línea de trazos: *t*~90~ cuando todos ven la salida (*d*~vis~ = 56 m). Con "
            "*d*~vis~ = 14 m y η = 0 una realización quedó trabada y no entra en los promedios (tampoco en la "
            "Fig. {fig:caudal-espera})."]),
        "caudal-espera": (pdf_png("caudal-espera-dvis"), 11.0, [
            "Caudal específico *J*/*d* (arriba) y espera media desde que cada agente ve la salida (abajo) en "
            f"función de *d*~vis~, para η = 0 y 0,4, con {fixed}. Media y desvío estándar sobre 10 realizaciones. "
            "Banda: rango experimental [4]."]),
        "caudal-a-ext": (pdf_png("caudal-a-extendido"), 11.0, [
            "Caudal específico *J*/*d* (arriba) y *t*~90~ (abajo) en función de *A*, hasta 10^4^ N, con *N* = 500 "
            "y todos viendo la salida. Media y desvío estándar sobre las realizaciones que llegan al 90 % de las "
            "salidas (Sec. 5.1.2). Banda: rango experimental [4]; línea punteada: *A* con el mayor *J*/*d*."]),
        "validacion": (validacion, 16.0, [
            "Caudal específico *J*/*d* (arriba) y *t*~90~ (abajo) para (a) cada paso temporal Δ*t* y (b) cada "
            "corte de la fuerza social, con *N* = 500, *A* = 2000 N y todos viendo la salida. Media y desvío "
            "estándar sobre 10 realizaciones."]),
    }


# --------------------------------------------------------------------------- tablas
TABLES = {
    "parametros": ("Parámetros fijos del modelo y de la simulación.", [3300, 1200, 2900, 1672], [
        ["Parámetro", "Símbolo", "Valor", "Fuente"],
        ["Lado de la sala", "*L*", "50 m", "TP5"],
        ["Ancho de la salida", "*d*", "0,8 m", "TP5"],
        ["Cantidad de agentes", "*N*", "500 (salvo en el barrido de *N*)", "TP5"],
        ["Radio", "*r*~i~", "uniforme entre 0,18 y 0,25 m", "TP5"],
        ["Masa", "*m*~i~", "80 kg · (*r*~i~ / 0,215 m)^2^", "[1], escalada con el área"],
        ["Rapidez deseada", "*v*~d~", "1,5 m/s", "TP5"],
        ["Tiempo de relajación", "τ", "0,5 s", "[1]"],
        ["Alcance de la fuerza social", "*B*", "0,08 m", "[1]"],
        ["Constante de contacto", "*k*", "1,2 · 10^5^ N/m", "[1]"],
        ["Constante de fricción", "κ", "2,4 · 10^5^ kg/(m·s)", "[1]"],
        ["Intervalo de la manada", "Δ*t*~d~", "0,5 s", "este trabajo"],
        ["Paso temporal", "Δ*t*", "2 · 10^−3^ s", "Apéndice B"],
        ["Corte de la fuerza social", "", "1 m entre bordes", "Apéndice B"],
    ]),
    "estudios": ("Estudios realizados: un parámetro por estudio.", [1500, 750, 2500, 1900, 1550, 872], [
        ["Estudio", "Varía", "Valores", "Fijo", "Escalares", "*t*~max~"],
        ["1. Fuerza social", "*A*", "0, 100, 250, 500, 750, 1000, 1500 y 2000 N", "*N* = 500; todos ven la salida",
         "*t*~90~, *J*/*d*", "4 · 10^3^ s"],
        ["", "*N*", "100 a 1000, de a 100", "*A* calibrado; todos ven la salida", "*J*/*d*", "4 · 10^3^ s"],
        ["2. Manada", "η", "0 a 1, de a 0,05", "*d*~vis~ = 7 m", "*t*~b~, *t*~90~, polarización media", "10^4^ s"],
        ["3. Visibilidad", "*d*~vis~", "1, 2, 3, 4, 5, 7, 10, 14, 20, 35 y 56 m", "η = 0 y 0,4",
         "*t*~b~, *t*~90~, *J*/*d*, espera", "2 · 10^4^ s"],
    ]),
}
TABLE_NOTE = ("En todos los puntos, 10 realizaciones con las mismas condiciones iniciales. Desde el estudio 2, "
              "*N* = 500 y el *A* calibrado en el estudio 1.")

# --------------------------------------------------------------------------- contenido
P = "p"
CONTENT = [
    ("h1", "1. Introducción"),
    (P, "sistema real. La evacuación de un recinto por una salida angosta: frente a la salida se forma una cola y "
        "el ritmo de egreso queda fijado por la salida. Por qué interesa estudiarlo."),
    (P, "los dos procesos que pueden limitar una evacuación: atravesar la salida y encontrarla. Quien no ve la "
        "salida tiende a seguir a los que tiene cerca (comportamiento de manada) [1]."),
    (P, "enfoque de modelado, sin ecuaciones: un modelo de fuerzas para peatones, el Social Force Model [1], y una "
        "regla de alineamiento del tipo de Vicsek [2] para la manada."),
    (P, "antecedente: el trabajo extiende el sistema de evacuación del TP5 (contacto sin fuerza social, todos los "
        "agentes conocen la salida) con fuerza social, visibilidad limitada y manada."),
    (P, "objetivos, uno por estudio: (1) qué intensidad de la fuerza social reproduce el caudal específico "
        "experimental y si ese caudal se mantiene al variar la cantidad de agentes; (2) cómo el ruido de la manada "
        "cambia la búsqueda de la salida y la evacuación; (3) desde qué distancia de visibilidad la salida, y no "
        "la búsqueda, pasa a limitar la evacuación."),

    ("h1", "2. Modelo"),
    ("h2", "2.1. Ecuación de movimiento"),
    (P, "los agentes como discos de radio *r*~i~ y masa *m*~i~, con posición **r**~i~(*t*) y velocidad "
        "**v**~i~(*t*), que obedecen la Ec. ({eq:sfm})."),
    ("eq", "sfm"),
    (P, "definir cada símbolo de la Ec. ({eq:sfm}). El primer término es la fuerza de deseo: lleva la velocidad "
        "hacia la deseada, de módulo *v*~d~ y dirección **e**~i~, en un tiempo característico τ. Los otros dos son "
        "las interacciones con los demás agentes y con las paredes (Sec. 2.2)."),
    ("h2", "2.2. Interacción entre agentes y con las paredes"),
    ("eq", "fij"),
    (P, "definir *r*~ij~ (suma de radios), *d*~ij~ (distancia entre centros), **n**~ij~ (versor de *j* a *i*), "
        "**t**~ij~ (versor tangencial), Δ*v*^t^~ji~ (velocidad relativa tangencial) y *g*(*x*) = max(*x*, 0). El "
        "papel de cada término: la fuerza social actúa antes del contacto y decae con la separación (*A* es su "
        "intensidad y *B* su alcance); el contacto y la fricción actúan solo cuando hay superposición."),
    ("eq", "fiw"),
    (P, "la fuerza con las paredes y los marcos de la salida tiene la misma forma, con *r*~i~ − *d*~iW~ "
        "(*d*~iW~: distancia del centro del agente a la pared *W*) [1]."),
    ("h2", "2.3. Dirección deseada"),
    (P, "**e**~i~ depende de lo que el agente percibe a menos de una distancia de visibilidad *d*~vis~, la única "
        "distancia de percepción del modelo (salida, paredes y vecinos). No hay oclusión entre agentes. Las tres "
        "reglas se esquematizan en la Fig. {fig:navegacion}."),
    ("fig", "navegacion"),
    (P, "regla de la salida: cuando la salida queda a menos de *d*~vis~, el agente se dirige a ella y la recuerda "
        "aunque deje de verla."),
    (P, "regla de manada, para quien no ve la salida (Ec. ({eq:vicsek})): toma la dirección media de las "
        "velocidades de los agentes que ve, él incluido, y le suma un giro al azar. Usa los versores de las "
        "velocidades, así que todos los vecinos pesan lo mismo. Es la regla de Vicsek [2], en lugar de la regla de "
        "manada de [1]. Se revisa de manera sincrónica cada Δ*t*~d~."),
    ("eq", "vicsek"),
    (P, "definir *j* (los agentes a menos de *d*~vis~, él incluido), *R*~η~ (giro al azar, uniforme en "
        "[−ηπ, ηπ]) y η (ruido, entre 0 y 1). Si la suma de versores se anula, se conserva la dirección anterior."),
    (P, "regla de paredes: la dirección deseada es la más cercana a la de la Ec. ({eq:vicsek}) que no tenga "
        "componente hacia ninguna pared a menos de *d*~vis~. Con una pared equivale a deslizar en paralelo; en una "
        "esquina, a alejarse de las dos. Las paredes no se recuerdan."),
    (P, "la dirección deseada cambia de golpe, pero la velocidad no: se relaja hacia *v*~d~ **e**~i~ según la "
        "Ec. ({eq:sfm}), en un tiempo del orden de τ (Fig. {fig:navegacion}b)."),

    ("h1", "3. Implementación"),
    ("h2", "3.1. Arquitectura del motor"),
    (P, "el motor, en C++20, y sus módulos: sala y agentes, condiciones iniciales, dirección deseada, fuerzas e "
        "integrador."),
    ("fig", "motor"),
    (P, "el bucle, paso por paso, referido a la Fig. {fig:motor}: (1) dirección deseada (quién ve la salida, "
        "manada cada Δ*t*~d~, paredes); (2) fuerzas; (3) integración; (4) se retira a los agentes que cruzaron la "
        "salida y se escribe el estado. Condiciones de fin: salieron todos, la realización quedó trabada o se "
        "llegó a *t*~max~."),
    (P, "separación entre simulación y análisis: el motor escribe solo el estado del sistema (posiciones y "
        "velocidades a intervalos fijos, instantes de salida e instantes en que cada agente ve la salida). Todos "
        "los observables se calculan después, en un programa aparte."),
    ("h2", "3.2. Integración temporal y cálculo de las fuerzas"),
    (P, "Beeman predictor-corrector con paso Δ*t* [5]. Hace falta el corrector porque las fuerzas dependen de la "
        "velocidad (deseo y fricción). No hace falta escribir las fórmulas: se cita [5]."),
    (P, "la aceleración inicial se evalúa con el estado inicial (con fuerza social no es nula) y se vuelve a "
        "evaluar cuando cambia la dirección deseada de algún agente."),
    (P, "búsqueda de vecinos con celdas y corte de la fuerza social a partir de una separación entre bordes; el "
        "valor del corte y su validación van en la Sec. 4.1 y en el Apéndice B."),
    ("h2", "3.3. Verificación"),
    (P, "un solo párrafo: sin fuerza social y con todos viendo la salida, el motor reproduce exactamente las "
        "salidas del motor del TP5; pruebas de la fuerza social (valor, tercera ley, corte) y del choque frontal."),

    ("h1", "4. Simulaciones"),
    ("h2", "4.1. Sistema simulado"),
    (P, "geometría y agentes (Fig. {fig:sistema} y Tabla {tab:parametros}): sala cuadrada de lado *L* = 50 m con "
        "una salida de ancho *d* = 0,8 m centrada en una pared; *N* = 500 agentes (salvo en el barrido de *N*) con "
        "radios uniformes entre 0,18 y 0,25 m, masa proporcional al área y *v*~d~ = 1,5 m/s."),
    ("fig", "sistema"),
    ("tab", "parametros"),
    (P, "punto al que apunta quien ve la salida: el más cercano del 60 % central de la salida [3]. Los agentes se "
        "retiran a 1 m de haberla cruzado."),
    (P, "condición inicial: posiciones al azar sin superposición y dirección al azar con rapidez *v*~d~. En todos "
        "los puntos de un barrido se usan las mismas 10 condiciones iniciales."),
    (P, "configuración numérica: Δ*t* = 2 · 10^−3^ s y corte de la fuerza social a 1 m entre bordes, los dos "
        "validados en el Apéndice B. En los estudios 2 y 3 el estado se escribe cada 1 s; en el estudio 1 "
        "alcanzan los instantes de salida."),
    (P, "fin de una realización: salen todos, se llega a *t*~max~ o queda trabada (300 s seguidos sin salidas "
        "mientras queda adentro algún agente que ya vio la salida). Las trabadas se informan aparte."),
    ("h2", "4.2. Observables"),
    (P, "población *n*(*t*), los agentes adentro de la sala, y su escalar *t*~90~ (Ec. ({eq:t90})), con *t*~(k)~ "
        "el instante de la *k*-ésima salida. Justificar por qué se usa *t*~90~ y no el instante de la última "
        "salida."),
    ("eq", "t90"),
    (P, "caudal específico (Ec. ({eq:caudal})): pendiente de la población entre el 10 % y el 90 % de las salidas, "
        "dividida por el ancho de la salida. Es una secante entre dos salidas, sin ajuste; *k*~10~ y *k*~90~ son "
        "los números de orden de esas salidas (50 y 451 con *N* = 500). Por qué se excluyen los extremos."),
    ("eq", "caudal"),
    (P, "fracción de agentes que todavía no vio la salida, *s*(*t*), y tiempo de búsqueda *t*~b~ (Ec. ({eq:tb})), "
        "con el mismo criterio del 90 % que *t*~90~."),
    ("eq", "tb"),
    (P, "polarización local de los agentes que buscan (Ec. ({eq:phi})): qué mide, por qué es local y no global, y "
        "por qué usa versores. *j* recorre los *n*~i~ agentes que buscan a menos de *d*~vis~ de *i*, él incluido; "
        "φ(*t*) promedia φ~i~ sobre los que buscan y tienen al menos un vecino. El escalar φ̄ es la media de "
        "φ(*t*) en el estacionario, mientras busca al menos la mitad de los agentes; cuándo empieza el "
        "estacionario se ve en la Sec. 5.2.2."),
    ("eq", "phi"),
    (P, "espera: tiempo entre que un agente ve la salida y sale; se promedia primero sobre los agentes de una "
        "realización."),
    (P, "promedios y barras de error (Ec. ({eq:media})): cada escalar *x*~m~ se calcula en una realización *m*; se "
        "informan la media y el desvío estándar sobre las *M* = 10 realizaciones de cada punto. Las que no llegan "
        "al 90 % de las salidas no entran en el promedio y se cuentan aparte. Por qué se divide por *M* − 1."),
    ("eq", "media"),
    (P, "diferencia pareada (Ec. ({eq:pareada})): resta de un escalar entre dos casos con la misma condición "
        "inicial, con el intervalo del 95 % de su media (t de Student con *M* − 1 grados de libertad). Es "
        "significativa si el intervalo no contiene al cero. Se usa en las Secs. 5.2.5 y 5.3.3 y en los Apéndices."),
    ("eq", "pareada"),
    ("h2", "4.3. Estudios realizados"),
    (P, "criterio general (Tabla {tab:estudios}): cada estudio varía un solo parámetro."),
    ("tab", "estudios"),
    (P, "estudio 1, fuerza social, con todos los agentes viendo la salida desde el inicio: barrido de *A* con "
        "*N* = 500. Criterio de calibración: el *A* cuyo *J*/*d* cae en el rango experimental, de 1,25 a "
        "2 p/(m·s) [4]; si cae más de uno, el más cercano al centro (criterio del grupo). Con ese *A*, barrido de "
        "*N* en la misma sala."),
    (P, "estudio 2, ruido de la manada, con *d*~vis~ = 7 m y el *A* calibrado."),
    (P, "estudio 3, distancia de visibilidad, con η = 0 y con el η del estudio 2 que más reduce *t*~90~ "
        "(Sec. 5.2.5). Con 56 m todos los agentes ven la salida desde el inicio (la esquina más lejana está a "
        "55,7 m): es la referencia."),

    ("h1", "5. Resultados"),
    ("h2", "5.1. Estudio 1: fuerza social"),
    ("h3", "5.1.1. Dinámica característica"),
    ("fig", "anim-a"),
    (P, "qué se observa en la Fig. {fig:anim-a}: sin fuerza social los agentes se comprimen contra la salida y se "
        "forman arcos que la frenan varios segundos; con *A* = 1000 y 2000 N se mantienen separados y la cola "
        "fluye."),
    ("h3", "5.1.2. Evolución temporal de la población"),
    ("fig", "poblacion-a"),
    (P, "lectura de la Fig. {fig:poblacion-a}: la pendiente y los tramos sin salidas. Con *A* = 0 quedan trabadas "
        "6 de las 10 realizaciones. De dónde se leen *t*~90~ y *J*."),
    (P, "realizaciones que llegan al 90 % de las salidas y entran en los promedios: 5 con *A* = 0, 8 con 100 N y "
        "9 con 250 N; desde 500 N, las 10."),
    ("h3", "5.1.3. Caudal específico y tiempo de evacuación en función de *A*"),
    ("fig", "caudal-a"),
    (P, "tendencia: *J*/*d* crece de 0,61 ± 0,05 a 2,82 ± 0,08 p/(m·s) entre *A* = 0 y 2000 N, y *t*~90~ baja de "
        "928 ± 55 a 202 ± 6 s."),
    (P, "calibración: caen en el rango experimental 750 N (1,36 ± 0,07 p/(m·s)) y 1000 N (1,66 ± 0,09 p/(m·s)). "
        "Se elige *A* = 1000 N por ser el más cercano al centro del rango. Es el *A* de los estudios 2 y 3."),
    ("h3", "5.1.4. Caudal específico en función de *N*"),
    ("fig", "caudal-n"),
    (P, "en qué se diferencia de la Fig. {fig:caudal-a}: cambia el input (*N*) y queda fijo *A* = 1000 N. "
        "Resultado: *J*/*d* no es constante. Baja de 2,32 ± 0,11 p/(m·s) con *N* = 100 a 1,44 ± 0,05 p/(m·s) con "
        "*N* = 1000, un 38 % menos; con *N* = 100 y 200 queda por encima del rango experimental y con 300, en su "
        "borde."),
    (P, "consecuencia: el *A* calibrado con *N* = 500 no reproduce un caudal específico independiente de *N*, "
        "como el que se espera en condiciones normales [4]."),
    ("h2", "5.2. Estudio 2: ruido de la manada"),
    ("h3", "5.2.1. Dinámica característica"),
    ("fig", "anim-eta"),
    (P, "qué se observa: con η = 0 la manada recorre la sala ordenada, cerca del borde; con η = 0,4 sigue junta "
        "pero más abierta; con η = 1 cada agente encuentra la salida por su cuenta."),
    ("h3", "5.2.2. Evolución temporal de la búsqueda y de la polarización"),
    ("fig", "manada-tiempo"),
    (P, "*s*(*t*): con η = 0 baja en pocos minutos, con η = 0,4 un poco más tarde y con η = 1 tarda miles de "
        "segundos."),
    (P, "φ(*t*): transitorio de unos 20 s; después queda cerca de 0,93 (η = 0), 0,83 (η = 0,4) o 0,16 (η = 1). "
        "Cada curva se corta cuando la mitad vio la salida: después quedan pocos buscando, con pocos vecinos, y φ "
        "sube solo porque pocas direcciones al azar se cancelan menos. De acá sale la ventana del estacionario de "
        "la Sec. 4.2: desde los 20 s hasta ese corte."),
    ("h3", "5.2.3. Tiempo de búsqueda y de evacuación en función del ruido"),
    ("fig", "t90-eta"),
    (P, "dos regímenes. Hasta η = 0,5, *t*~b~ es menor que *t*~90~ y *t*~90~ queda entre 309 y 335 s: limita la "
        "salida. Desde η = 0,55, *t*~90~ sigue a *t*~b~ a pocos segundos y crece hasta 9386 ± 448 s con η = 1: "
        "limita la búsqueda."),
    (P, "con η = 1, 3 de las 10 realizaciones no llegan al 90 % de las salidas antes de *t*~max~."),
    ("h3", "5.2.4. Polarización media en función del ruido"),
    ("fig", "polarizacion"),
    (P, "transición entre orden y desorden: φ̄ cerca de 0,95 hasta η = 0,2, empieza a bajar cerca de 0,3 y cae "
        "más rápido entre 0,5 y 0,8. Con η = 1 queda en 0,16 y no en 0, porque cada agente promedia pocas "
        "direcciones. Relacionarla con el cambio de régimen de la Fig. {fig:t90-eta}."),
    ("h3", "5.2.5. Diferencia de *t*~90~ con el caso en que todos ven la salida"),
    ("fig", "diferencia-eta"),
    (P, "resultado: con η ≤ 0,5 la diferencia es negativa y significativa en 8 de los 11 valores. La mayor es con "
        "η = 0,4: 34 ± 12 s menos. Ese η pasa al estudio 3."),
    ("h2", "5.3. Estudio 3: distancia de visibilidad"),
    ("h3", "5.3.1. Dinámica característica"),
    ("fig", "anim-dvis"),
    (P, "qué se observa: con 1 m la salida se encuentra al pasar junto a ella; con 5 m la manada pasa frente a la "
        "salida y una parte la ve, así que la cola se llena por tandas; con 56 m se forma una sola cola desde el "
        "inicio."),
    ("h3", "5.3.2. Evolución temporal de la población y de la búsqueda"),
    ("fig", "visibilidad-tiempo"),
    (P, "lectura: con 1 m las dos curvas coinciden (cada agente sale apenas encuentra la salida: limita la "
        "búsqueda); con 56 m nadie busca (limita la salida). La zona sombreada es la cola. Con 5 m es angosta: en "
        "su máximo, la cola tiene entre 158 y 201 agentes según la realización, contra 500 con 56 m."),
    ("h3", "5.3.3. Tiempo de búsqueda y de evacuación en función de *d*~vis~"),
    ("fig", "cruce-dvis"),
    (P, "definición del cruce (el *d*~vis~ en que *t*~b~ iguala al *t*~90~ de referencia, 336 ± 17 s) y su valor: "
        "cerca de 3 m con η = 0 y entre 5 y 7 m con η = 0,4. Con ruido hace falta ver más lejos para que la "
        "salida pase a limitar."),
    (P, "desde 10 m, *t*~90~ no se distingue de la referencia (diferencias pareadas entre −12 y +5 s, ninguna "
        "significativa)."),
    (P, "cerca del cruce, *t*~90~ queda por debajo de la referencia: −37 ± 36 s con η = 0 y 5 m, y −27 ± 18 s con "
        "η = 0,4 y 7 m. Vincularlo con la Sec. 5.2.5."),
    (P, "con *d*~vis~ = 1 m, *t*~b~ con η = 0 es el doble que con η = 0,4 (5531 ± 773 s contra 2787 ± 158 s). Se "
        "informa sin explicar el mecanismo, que no se muestra."),
    ("h3", "5.3.4. Caudal específico y espera en función de *d*~vis~"),
    ("fig", "caudal-espera"),
    (P, "mientras limita la búsqueda, *J*/*d* mide el ritmo al que llegan los agentes y no la capacidad de la "
        "salida: 0,09 ± 0,02 p/(m·s) con 1 m y η = 0. La espera crece de 3 s a 198 ± 11 s."),
    (P, "*J*/*d* es máximo cerca del cruce: 2,1 ± 0,1 p/(m·s) con 5 m y η = 0, contra 1,70 ± 0,11 p/(m·s) cuando "
        "todos ven la salida. Relacionarlo con la cola angosta de la Fig. {fig:visibilidad-tiempo}."),

    ("h1", "6. Conclusiones"),
    (P, "con *A* = 1000 N el caudal específico cae en el rango experimental con *N* = 500, pero no es constante: "
        "baja un 38 % de *N* = 100 a 1000."),
    (P, "con ruido de la manada hasta η = 0,5, la evacuación la limita la salida; con más ruido, la búsqueda."),
    (P, "ver la salida desde unos 3 m (η = 0) o 7 m (η = 0,4) alcanza para que la salida pase a limitar; desde "
        "10 m, el tiempo de evacuación es el de ver siempre la salida."),
    (P, "con ruido moderado, o cerca del cruce, el 90 % de los agentes sale antes que cuando todos ven la salida."),

    ("h1", "Apéndice A. Barrido extendido de la fuerza social"),
    (P, "motivo y configuración: el barrido de la Sec. 5.1.3 extendido hasta *A* = 10^4^ N, con las mismas "
        "condiciones iniciales, para ubicar el *A* que maximiza el caudal."),
    ("fig", "caudal-a-ext"),
    (P, "resultado: máximo en *A* = 3250 N, con *J*/*d* = 3,44 ± 0,08 p/(m·s); entre 2750 y 4000 N no se distingue "
        "de él con la diferencia pareada. Queda por encima del rango experimental, así que no cambia la "
        "calibración."),
    (P, "trabadas: desde 3000 N algunas realizaciones terminan trabadas con pocos agentes adentro (2 hasta 6000 N; "
        "de 3 a 14 con 10^4^ N): 1 de 10 con 3000 N, 6 con 4000 y 4500 N y todas desde 5000 N. Quedan quietos "
        "frente a los marcos, sin tocarse (verificado en una realización con 5000 N). Pasa después del 90 % de las "
        "salidas, así que no afecta a *J*/*d* ni a *t*~90~."),
    ("h1", "Apéndice B. Validación del paso temporal y del corte de la fuerza social"),
    (P, "configuración: *N* = 500, *A* = 2000 N, todos ven la salida; Δ*t* = 5 · 10^−4^, 10^−3^ y 2 · 10^−3^ s, y "
        "corte en 1 y 2 m. Explicar por qué *A* = 2000 N."),
    ("fig", "validacion"),
    (P, "criterio y resultado: las diferencias pareadas contra el valor más fino quedan dentro del intervalo del "
        "95 %, así que se usan Δ*t* = 2 · 10^−3^ s y el corte en 1 m."),
]

REFERENCES = [
    '[1] Dirk Helbing, Illés Farkas, Tamás Vicsek, "Simulating dynamical features of escape panic", Nature, '
    'vol. 407, pp. 487-490 (2000).',
    '[2] Tamás Vicsek, András Czirók, Eshel Ben-Jacob, Inon Cohen, Ofer Shochet, "Novel type of phase transition '
    'in a system of self-driven particles", Physical Review Letters, vol. 75, nro. 6, pp. 1226-1229 (1995).',
    '[3] Gabriel Baglietto, Daniel R. Parisi, "Continuous-space automaton model for pedestrian dynamics", '
    'Physical Review E, vol. 83, nro. 5, 056117 (2011).',
    '[4] Cátedra de Simulación de Sistemas, "Clase Teórica 6: Simulación de multitudes 1", 72.25 Simulación de '
    'Sistemas, ITBA, p. 23 (2026).',
    '[5] Cátedra de Simulación de Sistemas, "Clase Teórica 4: Simulaciones dirigidas por el paso temporal", '
    '72.25 Simulación de Sistemas, ITBA, p. 20 (2026).',
]

# --------------------------------------------------------------------------- XML
FONT = ('<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman" '
        'w:eastAsia="Times New Roman"/>')
NS_PIC = ('xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
          'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"')
MARK = re.compile(r"\*\*|\*|~|\^")


def parse(text: str, bold=False, italic=False, align=None) -> list[tuple[str, bool, bool, str | None]]:
    """Marcas: **negrita** (vectores), *itálica* (escalares), ~subíndice~, ^superíndice^."""
    out, pos = [], 0
    while pos < len(text):
        m = MARK.search(text, pos)
        if not m:
            out.append((text[pos:], bold, italic, align))
            break
        if m.start() > pos:
            out.append((text[pos:m.start()], bold, italic, align))
        token = m.group(0)
        end = text.find(token, m.end())
        if end < 0:
            raise ValueError(f"marca sin cerrar en: {text}")
        inner = text[m.end():end]
        if token == "**":
            out += parse(inner, True, italic, align)
        elif token == "*":
            out += parse(inner, bold, True, align)
        else:
            out += parse(inner, bold, italic, "subscript" if token == "~" else "superscript")
        pos = end + len(token)
    return out


def runs(text: str, size: int | None = None, bold: bool = False) -> str:
    xml = []
    for piece, b, i, align in parse(text, bold):
        props = FONT + ("<w:b/>" if b else "") + ("<w:i/>" if i else "")
        props += f'<w:vertAlign w:val="{align}"/>' if align else ""
        props += f'<w:sz w:val="{size}"/>' if size else ""
        xml.append(f'<w:r><w:rPr>{props}</w:rPr><w:t xml:space="preserve">{escape(piece)}</w:t></w:r>')
    return "".join(xml)


class Document:
    def __init__(self, rels: str):
        self.rels = rels
        self.media: dict[str, Path] = {}
        self.next_rel = 100
        self.next_shape = 10
        self.body: list[str] = []

    def relation(self, kind: str, target: str, external: bool = False) -> str:
        rid = f"rId{self.next_rel}"
        self.next_rel += 1
        mode = ' TargetMode="External"' if external else ""
        self.rels = self.rels.replace("</Relationships>", f'<Relationship Id="{rid}" Type="http://schemas.'
                                      f'openxmlformats.org/officeDocument/2006/relationships/{kind}" '
                                      f'Target="{escape(target)}"{mode}/></Relationships>')
        return rid

    def image(self, png: Path, width_emu: int, height_emu: int) -> str:
        name = f"informe{len(self.media) + 1}.png"
        self.media[name] = png
        rid = self.relation("image", f"media/{name}")
        self.next_shape += 1
        return (f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0" {NS_PIC}>'
                f'<wp:extent cx="{width_emu}" cy="{height_emu}"/><wp:docPr id="{self.next_shape}" '
                f'name="Imagen {self.next_shape}"/><wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/>'
                f'</wp:cNvGraphicFramePr><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/'
                f'drawingml/2006/picture"><pic:pic><pic:nvPicPr><pic:cNvPr id="0" name="{name}"/><pic:cNvPicPr/>'
                f'</pic:nvPicPr><pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch>'
                f'</pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{width_emu}" cy="{height_emu}"/>'
                f'</a:xfrm><a:prstGeom prst="rect"/></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline>'
                f'</w:drawing></w:r>')

    def hyperlink(self, url: str, size: int) -> str:
        rid = self.relation("hyperlink", url, external=True)
        return (f'<w:hyperlink r:id="{rid}" w:history="1"><w:r><w:rPr>{FONT}<w:color w:val="0563C1"/>'
                f'<w:u w:val="single"/><w:sz w:val="{size}"/></w:rPr><w:t xml:space="preserve">{escape(url)}</w:t>'
                f'</w:r></w:hyperlink>')

    def heading(self, text: str, level: int) -> None:
        self.body.append(f'<w:p><w:pPr><w:pStyle w:val="Heading{level}"/></w:pPr>{runs(text)}</w:p>')

    def instruction(self, text: str) -> None:
        self.body.append(f'<w:p><w:pPr><w:pStyle w:val="ListBullet"/></w:pPr>{runs("**Párrafo:** " + text)}</w:p>')

    def figure(self, number: int, png: Path, width_cm: float, caption: list) -> None:
        with Image.open(png) as im:
            ratio = im.height / im.width
        width = round(width_cm * EMU_CM)
        self.body.append('<w:p><w:pPr><w:keepNext/><w:spacing w:before="120" w:after="80"/><w:jc w:val="center"/>'
                         f'</w:pPr>{self.image(png, width, round(width * ratio))}</w:p>')
        parts = [runs(f"Figura {number}:", 20, bold=True), runs(" ", 20)]
        for piece in caption:
            parts.append(self.hyperlink(piece[1], 20) if isinstance(piece, tuple) else runs(piece, 20))
        self.body.append('<w:p><w:pPr><w:spacing w:after="240" w:line="240" w:lineRule="auto"/><w:jc w:val="both"/>'
                         f'</w:pPr>{"".join(parts)}</w:p>')

    @staticmethod
    def borders(value: str) -> str:
        return "".join(f'<w:{side} w:val="{value}" w:sz="0" w:space="0" w:color="auto"/>'
                       for side in ("top", "left", "bottom", "right", "insideH", "insideV"))

    def equation(self, number: int, png: Path, width_pt: float, height_pt: float) -> None:
        side, middle = 900, TEXT_WIDTH - 1800
        eq = self.image(png, round(width_pt * 12700), round(height_pt * 12700))

        def cell(width: int, content: str, align: str) -> str:
            return (f'<w:tc><w:tcPr><w:tcW w:w="{width}" w:type="dxa"/><w:vAlign w:val="center"/></w:tcPr>'
                    f'<w:p><w:pPr><w:spacing w:before="60" w:after="60"/><w:jc w:val="{align}"/></w:pPr>{content}'
                    f'</w:p></w:tc>')

        self.body.append(
            f'<w:tbl><w:tblPr><w:tblW w:w="{TEXT_WIDTH}" w:type="dxa"/><w:jc w:val="center"/>'
            f'<w:tblBorders>{self.borders("none")}</w:tblBorders><w:tblLayout w:type="fixed"/>'
            f'<w:tblCellMar><w:left w:w="0" w:type="dxa"/><w:right w:w="0" w:type="dxa"/></w:tblCellMar></w:tblPr>'
            f'<w:tblGrid><w:gridCol w:w="{side}"/><w:gridCol w:w="{middle}"/><w:gridCol w:w="{side}"/></w:tblGrid>'
            f'<w:tr>{cell(side, "", "left")}{cell(middle, eq, "center")}{cell(side, runs(f"({number})"), "right")}'
            f'</w:tr></w:tbl>')

    def table(self, number: int, caption: str, widths: list[int], rows: list[list[str]], note: str = "") -> None:
        self.body.append('<w:p><w:pPr><w:keepNext/><w:spacing w:before="200" w:after="80" w:line="240" '
                         f'w:lineRule="auto"/><w:jc w:val="both"/></w:pPr>{runs(f"Tabla {number}:", 20, bold=True)}'
                         f'{runs(" " + caption, 20)}</w:p>')
        rule = '<w:{0} w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
        out = [f'<w:tbl><w:tblPr><w:tblW w:w="{sum(widths)}" w:type="dxa"/><w:jc w:val="center"/><w:tblBorders>'
               f'{rule.format("top")}{rule.format("bottom")}</w:tblBorders><w:tblLayout w:type="fixed"/></w:tblPr>'
               f'<w:tblGrid>{"".join(f"<w:gridCol w:w={chr(34)}{w}{chr(34)}/>" for w in widths)}</w:tblGrid>']
        for k, cells in enumerate(rows):
            header = k == 0
            out.append('<w:tr>' + ('<w:trPr><w:tblHeader/></w:trPr>' if header else ""))
            for width, text in zip(widths, cells):
                border = f'<w:tcBorders>{rule.format("bottom")}</w:tcBorders>' if header else ""
                out.append(f'<w:tc><w:tcPr><w:tcW w:w="{width}" w:type="dxa"/>{border}</w:tcPr><w:p><w:pPr>'
                           f'<w:keepNext/><w:spacing w:before="40" w:after="40" w:line="240" w:lineRule="auto"/>'
                           f'</w:pPr>{runs(text, 20, bold=header)}</w:p></w:tc>')
            out.append("</w:tr>")
        out.append("</w:tbl>")
        self.body.append("".join(out))
        after = 240 if not note else 60
        if note:
            self.body.append('<w:p><w:pPr><w:spacing w:before="60" w:after="240" w:line="240" w:lineRule="auto"/>'
                             f'</w:pPr>{runs(note, 18)}</w:p>')
        else:
            self.body.append(f'<w:p><w:pPr><w:spacing w:after="{after}"/></w:pPr></w:p>')

    def reference(self, text: str) -> None:
        self.body.append(f'<w:p><w:pPr><w:spacing w:after="100"/><w:jc w:val="both"/></w:pPr>{runs(text)}</w:p>')


def numbering() -> dict[str, int]:
    """Números de figuras, ecuaciones y tablas en orden de aparición."""
    counters, numbers = {"fig": 0, "eq": 0, "tab": 0}, {}
    for kind, key in CONTENT:
        if kind in counters:
            counters[kind] += 1
            numbers[f"{kind}:{key}"] = counters[kind]
    return numbers


def resolve(text: str, numbers: dict[str, int]) -> str:
    def replace(m: re.Match) -> str:
        if m.group(1) not in numbers:
            raise KeyError(f"referencia sin destino: {m.group(1)}")
        return str(numbers[m.group(1)])
    return re.sub(r"\{((?:fig|eq|tab):[\w-]+)\}", replace, text)


def main() -> None:
    BUILD.mkdir(parents=True, exist_ok=True)
    numbers = numbering()
    figures = build_figures()
    equations = dict(zip(EQUATIONS, latex_pages("ecuaciones", [f"$\\displaystyle {e}$" for e in EQUATIONS.values()],
                                                  "1pt", 600)))

    with zipfile.ZipFile(TEMPLATE) as template:
        files = {name: template.read(name) for name in template.namelist() if not name.endswith("/")}
    document = files["word/document.xml"].decode()
    body_start = document.index("<w:body>") + len("<w:body>")
    paragraphs = list(re.finditer(r"<w:p[ >].*?</w:p>", document[body_start:], re.S))
    # Portada, índice y salto de página: los primeros 15 párrafos de la plantilla, tal cual.
    cover = document[body_start:body_start + paragraphs[14].end()]
    section = re.findall(r"<w:sectPr.*?</w:sectPr>", document, re.S)[-1]  # el de la sección principal

    doc = Document(files["word/_rels/document.xml.rels"].decode())
    for kind, value in CONTENT:
        if kind in ("h1", "h2", "h3"):
            doc.heading(value, int(kind[1]))
        elif kind == P:
            doc.instruction(resolve(value, numbers))
        elif kind == "fig":
            png, width, caption = figures[value]
            doc.figure(numbers[f"fig:{value}"], png, width,
                       [resolve(c, numbers) if isinstance(c, str) else c for c in caption])
        elif kind == "eq":
            png, w, h = equations[value]
            doc.equation(numbers[f"eq:{value}"], png, w, h)
        elif kind == "tab":
            caption, widths, rows = TABLES[value]
            doc.table(numbers[f"tab:{value}"], caption, widths, rows, TABLE_NOTE if value == "estudios" else "")
    doc.heading("Referencias", 1)
    for text in REFERENCES:
        doc.reference(text)

    files["word/document.xml"] = (document[:body_start] + cover + "".join(doc.body) + section
                                  + "</w:body></w:document>").encode()
    files["word/_rels/document.xml.rels"] = doc.rels.encode()
    for name, png in doc.media.items():
        files[f"word/media/{name}"] = png.read_bytes()
    files.pop("docProps/thumbnail.jpeg", None)
    rels = files["_rels/.rels"].decode() if "_rels/.rels" in files else None
    if rels and "thumbnail" in rels:
        files["_rels/.rels"] = re.sub(r'<Relationship [^>]*thumbnail[^>]*/>', "", rels).encode()
    with zipfile.ZipFile(OUTPUT, "w", zipfile.ZIP_DEFLATED) as out:
        for name, data in files.items():
            out.writestr(name, data)
    print(f"{OUTPUT.relative_to(ROOT)}: {len(numbers)} elementos numerados, "
          f"{OUTPUT.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
