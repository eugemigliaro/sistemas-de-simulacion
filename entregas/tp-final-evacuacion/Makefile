PYTHON ?= $(firstword $(wildcard python/.venv/bin/python ../tp3-billar-metegol/python/.venv/bin/python) python3)
export PYTHONPATH := $(CURDIR)/python/src
export MPLBACKEND := Agg

.PHONY: release test sanitize python-env dt corte fuerza-social manada visibilidad extra figures presentation informe videos delivery

release:
	$(MAKE) -C cpp release

test: release
	$(MAKE) -C cpp test
	$(PYTHON) -m unittest discover -s python/tests

sanitize:
	$(MAKE) -C cpp sanitize

python-env:
	python3 -m venv python/.venv
	python/.venv/bin/python -m pip install -r python/requirements.txt

# Validaciones numéricas (ver docs/decisiones.md).
dt: release
	$(PYTHON) scripts/run_dt.py && $(PYTHON) scripts/resumen_dt.py
corte: release
	$(PYTHON) scripts/run_corte.py && $(PYTHON) scripts/resumen_corte.py

# Estudios (ver docs/decisiones.md).
fuerza-social: release
	$(PYTHON) scripts/run_fuerza_social.py && $(PYTHON) scripts/resumen_fuerza_social.py
	$(PYTHON) scripts/puerta_fuerza_social.py
	$(PYTHON) scripts/run_fuerza_social_extendido.py && $(PYTHON) scripts/resumen_fuerza_social_extendido.py
manada: release
	$(PYTHON) scripts/run_manada.py && $(PYTHON) scripts/resumen_manada.py
	$(PYTHON) scripts/puerta_manada.py
visibilidad: release
	$(PYTHON) scripts/run_visibilidad.py && $(PYTHON) scripts/resumen_visibilidad.py
	$(PYTHON) scripts/orbitas_visibilidad.py

# Punto extra (del TP5): tiempos de reloj con radios iguales. Con la computadora sin otras tareas.
extra: release
	$(PYTHON) scripts/run_extra.py && $(PYTHON) scripts/resumen_extra.py
	$(PYTHON) scripts/figura_extra.py

# Presentación y entrega.
presentation:
	$(PYTHON) scripts/build_presentation.py
# Esqueleto del informe (docx con figuras, ecuaciones y tablas; el texto se redacta en Google Docs).
informe:
	$(PYTHON) scripts/build_informe.py
figures:
	$(PYTHON) scripts/build_figures.py
# Animaciones: las de los estudios (corridas del motor) y la explicativa del modelo (Manim,
# presentacion/manim/navegacion.py), con su fotograma para el PDF.
MANIM ?= $(firstword $(wildcard $(HOME)/.local/bin/manim) manim)
videos:
	$(PYTHON) scripts/run_animaciones.py
	$(PYTHON) scripts/build_videos.py
	$(MANIM) -r 1440,1080 --fps 30 --media_dir presentacion/.build/manim presentacion/manim/navegacion.py Navegacion
	mkdir -p presentacion/videos
	cp presentacion/.build/manim/videos/navegacion/1080p30/Navegacion.mp4 presentacion/videos/navegacion.mp4
	ffmpeg -y -v error -ss 8.2 -i presentacion/videos/navegacion.mp4 -frames:v 1 presentacion/figuras/anim-navegacion.png
