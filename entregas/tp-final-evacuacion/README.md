# TP final — Evacuación con fuerza social, manada y visibilidad

Grupo 07, comisión S: Eugenio Migliaro, Francisco Costa y Franco Branda. Trabajo práctico en lugar del final escrito; exposición el 11/12/2026 a las 14 h (a confirmar), con presentación, informe y código. La consigna acordada con la cátedra está en [docs/consigna.md](docs/consigna.md).

Extiende el problema 2 del TP5 (sala de 50 m, puerta de 0,8 m, 500 agentes) con el SFM completo de Helbing, Farkas y Vicsek [B26]: fuerza social, distancia de visibilidad y regla de manada. Se resuelve con TSDMD (Beeman) en un motor en C++20 que conserva el EDMD y el híbrido del TP5. El post-proceso y las animaciones son programas aparte, en Python, que leen los archivos de texto del motor.

## Estructura

| Carpeta | Contenido |
|---|---|
| `cpp/include/tpf`, `cpp/src` | Motor: modelo y sala, condiciones iniciales, fuerzas del SFM con celdas, navegación (visibilidad, reflexión y manada), Beeman, EDMD, híbrido, choque aislado, E/S y CLI |
| `cpp/tests` | Pruebas del motor |
| `python/src/tpfanalysis` | Lectura de salidas, observables (población, t90, caudal específico, búsqueda, polarización), estadística, estilo y animación |
| `python/tests` | Pruebas del post-proceso |
| `scripts` | Corridas de cada estudio y resúmenes |
| `experiments/results` | Resúmenes de los estudios (`experiments/raw` no se versiona) |
| `docs` | Consigna, decisiones y recomendaciones modificadas |

## Uso

```bash
make release    # motor
make test       # pruebas de C++ y de Python
```

```bash
cpp/build/release/tpf evacuate --social-a 2000 --visibility 7 --panic 0.5 --seed 1 --dt 2e-3 --output corrida.txt
cpp/build/release/tpf evacuate --social-a 2000 --visibility 7 --herd-model vicsek --herd-noise 0.25 --seed 1 --dt 2e-3 --output corrida.txt
```

La primera usa la regla de manada de Helbing (`--panic`); la segunda, el modelo del grupo: Vicsek con los versores de las velocidades de los agentes a menos de d_vis, ruido η en la escala del TP2 (`--herd-noise`, en [0, 1]: giro uniforme en [−ηπ, ηπ]) y paredes visibles evitadas (ver `docs/decisiones.md`).

`tpf --help` lista todas las opciones. La salida tiene una cabecera `#` con los parámetros y un renglón `agent <id> <radio> <masa>` por agente. Después vienen, en orden de tiempo:

- cuadros `frame <t> <adentro>`, cada `--output-dt`, con un renglón `<id> x y vx vy modo ex ey` por agente, donde (ex, ey) es la dirección deseada de los que no ven la puerta (0 0 si la ven);
- los instantes de salida `exit <t> <id>`;
- los instantes en que cada agente ve la puerta, `seen <t> <id>` (t = 0 si arranca viéndola);
- en el híbrido, los cambios de modo `mode <t> <id> <modo>`.

El pie es un renglón `# end_time <t> exited <n> remaining <n> clogged <0|1> wall_seconds <s>`: el instante final, cuántos salieron y cuántos quedan, `clogged 1` si terminó trabada (300 s sin salidas con alguien adentro que ya vio la puerta) y el tiempo de reloj del bucle de simulación. El motor no escribe contadores del esquema: todos los observables se calculan en el post-proceso (corrección del TP5).

Con `--social-a 0` y visibilidad total (la opción por defecto), el motor reproduce exactamente el del TP5 (ver docs/decisiones.md).
