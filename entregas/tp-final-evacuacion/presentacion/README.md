# Presentación del TP final

- `SdS_TPF_2026Q2G07CS_Presentacion.tex`: fuente Beamer, con el formato del TP4 y el TP5. Cada diapositiva lleva un título, una figura o un esquema y pocas líneas; lo demás se dice.
- `valores.tex`: números de los resultados. Lo genera `scripts/build_figures.py` desde `experiments/results`; no editarlo a mano. Lo que todavía no tiene datos aparece como "[pendiente]" en el PDF.
- `enlaces.json`: enlaces públicos de las diez animaciones (claves `navegacion`, `a0`, `a1000`, `a2000`, `eta0`, `eta04`, `eta1`, `dvis1`, `dvis5` y `dvis56`). Cada estudio lleva tres: los dos extremos del barrido y el valor intermedio que se usa en el resto del trabajo. `build_presentation.py` los escribe en `enlaces.tex`, debajo de cada fotograma; mientras falten, dice "Enlace de YouTube pendiente". Van en la forma corta `https://youtu.be/<código>`, aunque los videos se subieron como Shorts: la dirección `youtube.com/shorts/...` no entra en una línea debajo de un fotograma de un tercio de ancho.
- `figuras/`: figuras (PDF y PNG) y fotogramas de las animaciones (`anim-*.png`).
- `manim/navegacion.py`: animación explicativa de la regla de la dirección deseada (manada, paredes y salida), con Manim y fondo blanco, como las diapositivas.
- `videos/`: los MP4 que se suben a YouTube y se embeben en el PPTX. No se versionan.
- `SdS_TPF_2026Q2G07CS_Presentacion.pptx`: versión para exponer, con las animaciones embebidas [GPRES 2.4.8].
- `GUION.md`: lo que se dice en cada diapositiva, con el reparto y los tiempos.

No lleva declaración de uso de IA: la consigna de esta entrega no la pide (decisión del usuario, 07/12).

El PDF que se entrega queda en `../entrega-final/SdS_TPF_2026Q2G07CS_Presentación.pdf`.

## Regenerar

Desde `entregas/tp-final-evacuacion`, con todas las corridas en la misma computadora (ver `docs/decisiones.md`, "Corridas finales en esta computadora"):

```bash
make fuerza-social manada visibilidad dt corte   # corridas y resúmenes
make videos         # animaciones de los estudios, la de Manim y sus fotogramas
make figures        # figuras y valores.tex
make presentation   # PDF oficial y PPTX
```

`make fuerza-social` incluye el barrido extendido de A del apéndice. `make figures` necesita además el resumen del punto extra (`make extra`), que ya está versionado.

## Antes de entregar

1. Repartir el guion entre los tres y ensayar: la defensa es de 20 min (dato del grupo, 07/12) [GPRES 3.1 y 3.2].
2. Probar el PPTX con los videos en la computadora de la exposición.

Los videos ya están en YouTube y sus enlaces en `enlaces.json` (10/12). Si se vuelve a generar alguno, hay que subirlo de nuevo y cambiar su enlace.
