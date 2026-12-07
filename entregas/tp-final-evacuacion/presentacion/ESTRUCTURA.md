# Estructura de la presentación del TP final

Plan de diapositivas acordado antes de escribir el `.tex`. Se arma sobre tres documentos:
[GPRES](../../../material/extraido/GPRES.txt) (formato), la devolución de Parisi al TP final
([consigna.md](../docs/consigna.md)) y las correcciones de TP2, TP3 y TP5, que según GPRES 3.3
se penalizan si se repiten.

Tiempo: 20 min de defensa (dato del grupo, 07/12; GPRES 1.3 da 10 a 15 min para los TP). Objetivo: 27 diapositivas de contenido (TP5 tuvo 42 y la
devolución fue "presentación sobrecargada").

## Errores corregidos de TP2, TP3 y TP5

Lista de control; cada fila se verifica sobre el PDF antes de entregar.

| # | Error | TP | Cómo se evita acá |
|---|---|---|---|
| 1 | "Presentación sobrecargada", "no redactar" | TP2, TP3, TP5 | Sin párrafos: bullets de a lo sumo dos renglones. Tope de 27 diapositivas |
| 2 | Observables calculados en el motor | TP2 D7, TP5 | Ya resuelto: el motor solo escribe el estado; todo observable sale del post-proceso |
| 3 | En Introducción va el modelo abstracto, sin configuración particular ni resultados | TP3 D3, TP5 | Introducción = SFM, manada y visibilidad en general. La sala, N y los parámetros van a Simulaciones |
| 4 | Casi toda la Implementación era descripción del modelo | TP5 | Implementación = solo motor: Beeman, celdas, arquitectura |
| 5 | Estructura por estudio: animación → evolución temporal → input vs escalar | TP3 D18, D20 | Las tres diapositivas de cada estudio, en ese orden, y antes se dice qué se varía |
| 6 | No explicitar sobre qué se promedia ni cuántas realizaciones | TP2 D12, TP3 D14 | Diapositiva de observables con la definición y "media sobre 10 realizaciones independientes" |
| 7 | Resultados no pedidos en el cuerpo | TP3 D16, TP5 D29–D32 | Al apéndice: validación de dt y del corte, diagnósticos de puerta, órbitas, arco sin contacto |
| 8 | Ajustes no pedidos (N^alpha) | TP5 D31 | Ningún ajuste. Puntos con barras de error y, como guía para el ojo, rectas entre puntos [GPRES 2.4.6] |
| 9 | Duplicar información entre figura, tabla y texto | TP2, TP3 D22, TP5 D31 | Cada número aparece una sola vez. Los parámetros fijos, al costado de la figura [GPRES 1.7] |
| 10 | Cifras significativas según el error | TP3 D20, D22 | `valores.tex` las redondea al error [GPRES 1.10] |
| 11 | Ejes con escalas arbitrarias; curvas superpuestas indistinguibles | TP5 (b) | Ejes hasta donde llegan los datos. Trazos y marcadores distintos |
| 12 | Reportar números de semilla | TP3 D21 | No se nombran semillas; se dice "10 realizaciones" |
| 13 | Animar la evolución temporal; heatmaps para evolución temporal | TP3 D17, D18 | Las animaciones son de la sala; las evoluciones son figuras fijas |
| 14 | Figuras y UML con letra chica | TP2 D8 | Fuente de al menos 20 pt en las figuras [GPRES 1.8] |
| 15 | Esquemas sin etiquetas | TP2 D11 | El esquema de la sala rotula L, d, d_vis y r_i |
| 16 | Afirmaciones cuantitativas sin justificar ("7,7 veces", "bastante exponencial") | TP2 D16, TP3 | Toda comparación, con su diferencia pareada y el intervalo del 95 % |
| 17 | Datos que no son parámetros del sistema (t_max, dt, M) | TP2 | dt, t_max y el criterio de atasco van como parámetros de simulación, separados de los del modelo |
| 18 | Parámetros escritos adentro de la figura y tapados por las curvas | TP3 D22 | Al costado, con `\figura` |

De la devolución de Parisi al TP final: las diapositivas se arman "como si fueran a dar una
clase" a alguien que ve el tema por primera vez.

## Diapositivas

Numeración de contenido; las diapositivas de sección no se cuentan ni se numeran [GPRES 1.13].

### Portada
1. Título, grupo 07 comisión S, integrantes, fecha.

### Introducción (máximo 3 [GPRES 2.1]) — modelo abstracto, sin sala ni números
2. **Sistema real.** Evacuación de un recinto por una salida angosta: qué se observa en la
   realidad (arcos, presión, gente que no sabe dónde está la salida). Qué se quiere entender.
3. **Social Force Model** [B26]. Ecuación de movimiento: fuerza de deseo, fuerza social,
   contacto con fricción, también con paredes. Ec. (1) a (3). Sin valores particulares.
4. **Qué hace un agente que no ve la salida.** Visibilidad con memoria y regla de manada
   (Vicsek sobre los versores de las velocidades de los vecinos, con ruido η y paredes).
   Ec. (4) y (5).

### Implementación — solo el motor [GPRES 2.2, corrección 4]
5. **Integración: Beeman predictor-corrector.** Por qué TSDMD y no EDMD con fuerza social
   (la fuerza actúa a toda distancia: no hay vuelo libre).
6. **Arquitectura y celdas.** Diagrama del motor en C++20: celdas para las fuerzas, revisión
   de la manada cada Δt_d, navegación, E/S. El post-proceso queda afuera [GPRES 2.2].

### Simulaciones [GPRES 2.3]
7. **Sistema particular.** Esquema rotulado de la sala: L = 50 m, puerta d = 0,8 m, N agentes,
   d_vis, radios. Tabla de parámetros del modelo (fijos) separada de los de simulación
   (dt, t_max, criterio de atasco) [corrección 17].
8. **Observables.** Definición matemática de población n(t), caudal específico J/d,
   polarización φ(t) y fracción que vio la puerta; y de los escalares que salen de cada una
   (t90, J/d del tramo recto, φ media en el estacionario, búsqueda del 90 %). Cómo se promedia:
   media y desvío sobre 10 realizaciones independientes [corrección 6].
9. **Los tres estudios.** Una variable independiente por estudio, con su rango y qué queda fijo.

### Resultados [GPRES 2.4]
**Estudio 1 — fuerza social (A), visibilidad total**
10. Animación: A = 0 contra A = 2000 N (arco que traba contra flujo que sale).
11. Población n(t) para esos dos A → de ahí t90 y la pendiente que da J/d.
12. J/d y t90 en función de A, con barras de error y la banda experimental de
    1,25 a 2,0 p/(m·s). A elegido: 1000 N.
13. **Prueba del A calibrado:** J/d en función de N (100 a 1000). El caudal no es constante.
14. **Por qué:** fracción de agentes que se tocan frente a la puerta en función de N.
    La fuerza social se pierde con la presión.

**Estudio 2 — manada (η), d_vis = 7 m**
15. Animación: η = 0 contra η = 1.
16. Fracción que ya vio la puerta y φ(t), para esos dos η → búsqueda del 90 % y φ media.
17. t90 y búsqueda del 90 % en función de η. Hasta η ≈ 0,4 manda la puerta; desde 0,5, la búsqueda.
18. φ media en función de η: la transición orden–desorden del TP2.
19. **Mínimo de t90 con ruido intermedio:** diferencia pareada contra visibilidad total,
    con intervalos del 95 %, y J/d.

**Estudio 3 — visibilidad (d_vis), con η = 0 y η = 0,4**
20. Animación: d_vis = 1 m contra d_vis = 56 m.
21. Población y fracción que vio la puerta para esos dos d_vis.
22. Búsqueda del 90 % y t90 en función de d_vis, los dos η, en escala logarítmica en x
    [GPRES 2.4.7]. El cruce: dónde deja de limitar la búsqueda.
23. J/d y espera media en función de d_vis: quién espera a quién.

**Punto extra (del TP5)**
24. Tiempo de reloj de TSDMD, EDMD e híbrido, radios del TP5 contra radios iguales:
    la figura única pedida, con las 6 curvas.

### Conclusiones
25. Conclusiones, solo sobre lo mostrado [GPRES 2.5].
26. Declaración de uso de IA.
27. Cierre.

### Apéndice (no se expone) [corrección 7]
- Validación del paso temporal y del corte de la fuerza social.
- Arco sin contacto con A = 2000 N.
- Diagnóstico de la puerta en los estudios 1 y 2 (huecos, contactos, rapidez).
- Órbitas con d_vis = 1 m y por qué el ruido ayuda.
- Corrida trabada del estudio 3.
- Pilotos descartados de la regla de manada con memoria.

## Pendiente antes de entregar
1. **Diapositiva 16: extender el barrido de A para que se vea el óptimo.** Hoy llega a
   2000 N y la curva de J/d termina subiendo, así que el máximo queda afuera de la figura.
   Corridas exploratorias con 3000 y 5000 N lo ubican cerca de 3000 N (ver `GUION.md` y
   `docs/decisiones.md`); falta barrerlo con la grilla del estudio y las 10 semillas, y
   rehacer `caudal-a.pdf`. Decidir si va en el cuerpo o en el apéndice: el óptimo cae un
   70 % por encima de la banda experimental, así que no cambia la calibración.
2. **Diapositiva 17: decidir si se recorta el texto del costado.** Dos de los cinco bloques
   se leen directamente de la figura (los valores extremos de J/d y que con N ≤ 200 queda
   por encima de la banda), así que podrían pasar a lo hablado. Ver `GUION.md`. Sin decidir.
3. Terminar las corridas y regenerar los CSV (verificar que coincidan con los archivados).
4. Figuras y `valores.tex`.
5. Videos de las seis animaciones, subirlos y completar `enlaces.json` [GPRES 2.4.8, p. 3].
6. Guion con reparto balanceado entre los tres integrantes [GPRES 3.1, 3.2].
7. Ensayar y cronometrar: 20 min.
8. Pasar la lista de control de errores corregidos sobre el PDF.
