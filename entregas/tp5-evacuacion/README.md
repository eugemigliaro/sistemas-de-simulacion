# TP5 — Dinámica peatonal: evacuación con esquema híbrido (problema 2)

Grupo 07, comisión S: Eugenio Migliaro, Francisco Costa y Franco Branda. Entrega: PDF de la presentación y ZIP del motor, por Campus, antes del 16/11/2026 a las 13 h [TP05, p. 1].

Evacuación de N = 500 agentes de una sala de 50 m con una puerta de 0,8 m, con el SFM sin fuerza social [TP05, p. 3] [B26], resuelta con tres esquemas: TSDMD puro, EDMD puro e híbrido EDMD + TSDMD [TP05, p. 4]. El motor está en C++20; el post-proceso y las animaciones son programas aparte, en Python, que leen los archivos de texto que escribe el motor [TP05, p. 1].

## Estado

Entregado el 16/11/2026; la versión final (PDF de la presentación y ZIP del motor) está en [`entrega-final/`](entrega-final/). Nota: 7.

## Devolución de la cátedra

La devolución está catalogada como [COR05] en `material/catedra/practica/correcciones-tp5.md`. El contraste con esta entrega está en `wiki/temas/elusion-evacuacion-y-tp5.md` y las lecciones generales en `wiki/temas/comunicacion-cientifica.md`. Lo propio de este código:

- El motor acumula `agent_steps` e `isolated_unrelaxed_steps` en el bucle (`cpp/src/hybrid.cpp`, `cpp/src/tsdmd.cpp`) y los escribe en el pie de la salida. De ahí salen el 68,5 % de tiempo-agente en TSDMD y el 67 % de pasos aislados sin relajar de la D14. La cátedra lo marcó, igual que en el TP2: los observables se calculan en el post-proceso. El primero se obtiene de las líneas `mode` y `exit`; el segundo, de los cuadros. No se refactorizó porque la entrega ya fue evaluada. El motor del TP final (`tpf`) heredó los mismos contadores.
- Punto (a): D25 grafica cuántos agentes hay en cada esquema, no la fracción que pide la consigna. `mode_counts` ya da los conteos; falta dividir por los agentes adentro.
- Punto (b): el eje de D26 llega a ~380 s porque dibuja las trabadas hasta el corte. La última salida de las corridas que terminan es a los 117 s (EDMD).
- Punto (c): D29 no muestra la referencia de EDMD puro y, en el wall-clock de D28, EDMD (176 ms) queda fuera del eje. El punto extra del TP final repite este punto.

## Estructura

| Carpeta | Contenido |
|---|---|
| `cpp/include/tp5`, `cpp/src` | Motor: modelo y sala, condiciones iniciales, fuerzas del SFM con celdas, Beeman, EDMD (patadas o relajación analítica), híbrido, choque aislado, E/S y CLI |
| `cpp/tests` | Pruebas del motor |
| `python/src/tp5analysis` | Lectura de salidas, observables (población, t_evac, caudal, modos), estadística, estilo de figuras y animación |
| `python/tests` | Pruebas del post-proceso |
| `scripts` | Corridas de cada estudio, resúmenes y material de la consulta |
| `experiments/results` | Resúmenes de los estudios (`experiments/raw` y `experiments/logs` no se versionan) |
| `consulta` | Figuras y animaciones para la consulta del 06/11 sobre los atascos |
| `docs/decisiones.md` | Decisiones de modelado, implementación y análisis, con sus resultados |
| `docs/recomendaciones-modificadas.md` | Decisiones en las que el grupo modificó la recomendación del agente de programación |

## Uso

```bash
make release          # motor
make test             # pruebas de C++ y de Python
make dt               # cada estudio: corre lo que falta y resume (ver Makefile)
```

```bash
cpp/build/release/tp5 evacuate --scheme hybrid --t-star 0.05 --dt 2e-3 --seed 1 --output-dt 0.1 --output corrida.txt
cpp/build/release/tp5 collision --dt 1e-3 --offset 0.5
```

`tp5 --help` lista todas las opciones. La salida tiene una cabecera `#` con los parámetros y un renglón `agent <id> <radio> <masa>` por agente. Después vienen, en orden de tiempo:

- cuadros `frame <t> <adentro>`, cada `--output-dt`, con un renglón `<id> x y vx vy modo` por agente (modo 0 = TSDMD, 1 = EDMD);
- los instantes de salida `exit <t> <id>`;
- los cambios de modo `mode <t> <id> <modo>`.

El pie resume la corrida e incluye `clogged 1` si terminó por atasco (300 s sin salidas). Python usa `python/.venv` (`make python-env`) o, si no existe, el entorno del TP3. `TP5_WORKERS` fija cuántas corridas van en paralelo.

## Tiempos de ejecución (puntos c y d)

Se miden todos en una misma computadora, con el mismo commit, sin otras tareas y con 4 corridas a la vez: `make tiempos-c` y `make tiempos-d`. El script guarda los datos del equipo en `experiments/results/maquina.json`.
