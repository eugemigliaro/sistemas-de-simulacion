PYTHON ?= $(firstword $(wildcard python/.venv/bin/python ../tp3-billar-metegol/python/.venv/bin/python) python3)
export PYTHONPATH := $(CURDIR)/python/src
export MPLBACKEND := Agg

.PHONY: release test sanitize python-env dt corte fuerza-social manada visibilidad extra figures presentation videos delivery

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
figures:
	$(PYTHON) scripts/build_figures.py
videos:
	$(PYTHON) scripts/run_animaciones.py
	$(PYTHON) scripts/build_videos.py
