# Decisiones del TP final — Evacuación con fuerza social, manada y visibilidad

La consigna está en [consigna.md](consigna.md). Las decisiones en las que el grupo modificó la recomendación del agente están en [recomendaciones-modificadas.md](recomendaciones-modificadas.md); acá figuran todas, con su fuente o su justificación. Lo marcado como **inferencia** no está en la consigna ni en los papers.

## Sistema

- Sala del TP5: L = 50 m, puerta de d = 0,8 m centrada en la pared y = 0, N = 500 (salvo el barrido de N del estudio 1). Radios uniformes en [0,18; 0,25] m y v_d = 1,5 m/s [TP05, p. 3]. El grupo eligió esta sala, en lugar de la de 15 m de la figura 3 de [B26, p. 4], para comparar con el TP5.
- Masa proporcional al área, m_i = 80 kg·(r_i/0,215 m)², como en el TP5, donde la cátedra la aceptó (consulta del 06/11).
- τ = 0,5 s, k = 1,2·10⁵ N/m y κ = 2,4·10⁵ kg/(m·s) [B26, p. 2].
- Targets y retiro como en el TP5:
  - Adentro, el punto más cercano del 60 % central de la puerta [B28, p. 4].
  - Al cruzar la línea de la puerta, alejarse de ella (−ŷ debajo de la puerta).
  - Retiro a 1 m de la puerta [TP05, p. 3].

## Modelo

### Fuerza social

- Es A exp((r_ij − d_ij)/B) n_ij entre agentes y A exp((r_i − d_iW)/B) n_iW con las paredes y los marcos de la puerta [B26, pp. 1–2].
- B = 0,08 m fijo [B26, p. 2]. Parisi lo confirmó ("entiendo que B queda fijo, perfecto").
- A es el input del estudio 1; por defecto vale 2000 N, el del paper.
- **Corte:** se ignora si la separación entre bordes supera 1 m. Con A = 2000 N vale ahí 0,0075 N, unas 3·10⁻⁵ veces la fuerza de deseo m v_d/τ ≈ 240 N. Validado contra un corte de 2 m (ver Validaciones numéricas).
- **Inferencia:** como no hay oclusión, la fuerza actúa también entre un agente que ya salió y uno adentro, a través de la pared. Solo pasa en el metro previo al retiro.

### Visibilidad

- Un agente ve la puerta cuando la distancia de su centro al segmento de la puerta es menor que d_vis, y desde entonces la recuerda.
- No hay oclusión por otros agentes.
- Al cruzar la línea de la puerta cuenta como que la vio.
- El motor escribe `seen <t> <id>`; con t = 0 si arranca viéndola.

### Dirección propia y reflexión

- Cada agente sortea al principio una dirección propia al azar [B26, p. 4]. Lo hace con un generador aparte, así que con la misma semilla las posiciones y los radios son los del TP5, y las direcciones propias no dependen ni de d_vis ni de p.
- El que ve la puerta arranca hacia ella; los demás, con v = v_d por su dirección propia.
- **Reflexión** [B26, p. 4]: si el borde del agente está a menos de 0,5 m de una pared (o de un marco) y su dirección apunta hacia ella, e ← e − 2 (e·n) n.
- La reflexión se dispara a distancia y no al contacto. Con A = 2000 N, la fuerza social de la pared iguala a la de deseo a B ln(A τ/(m v_d)) ≈ 0,17 m, así que el agente se frena antes de tocarla. El choque físico lo sigue resolviendo el SFM.

### Manada

- Regla: e ← Norm[(1 − p) e_propia + p ⟨e_j⟩] [B26, p. 3].
- ⟨e_j⟩ es el versor de la suma de las direcciones deseadas de los vecinos adentro de la sala a menos de R = 5 m entre centros [B26, p. 4]. Incluye a los que ya ven la puerta, que apuntan hacia ella.
- Sin vecinos, o si la suma se anula, queda e_propia.
- **Revisión sincrónica cada Δt_d = 0,5 s** (propuesta del grupo), como el Δt de Vicsek en el TP2. Entre revisiones, la dirección deseada no cambia, así que el ritmo de la manada no depende del dt numérico. Δt_d = τ porque la velocidad tarda del orden de τ en seguir un cambio de la dirección deseada. Falta una prueba de sensibilidad con 0,25 y 1 s.
- **Memoria:** abierto, ver más abajo. El motor admite las dos opciones (`--herd-memory 1|0`). También admite un ruido angular opcional por revisión (`--herd-noise eta`) y las variantes A y B, todo apagado por defecto.

### Atasco

- Una corrida queda trabada si pasan 300 s seguidos sin salidas con alguien adentro que ya vio la puerta.
- El reloj arranca en la última salida, o cuando aparece alguien que ve la puerta. Mientras solo quedan agentes buscándola, no corre: no están trabados.
- Corrección del 01/12: la primera versión medía desde la última salida, y marcaba como trabada la corrida en el instante en que alguien veía la puerta después de una búsqueda de más de 300 s (p = 0, semilla 401, t = 2636 s).

## Esquema numérico

- TSDMD con Beeman, como en el TP5.
- La aceleración inicial a(0) = a(−dt) se evalúa con el estado inicial, porque con fuerza social no es cero.
- Cuando cambia la dirección deseada de algún agente (ve la puerta, se refleja o revisa su dirección), se reevalúa a(t_n) con los contactos del paso.
- EDMD puro y el híbrido son los del TP5, sin cambios. Solo admiten A = 0 y visibilidad total.
- dt = 2 ms, el del TP5, validado con la fuerza social (ver Validaciones numéricas).
- **Salida sin observables (02/12, corrección del TP5).** La cátedra marcó en el TP5 "Ojo con calcular observables en el motor", por los contadores `agent_steps` e `isolated_unrelaxed_steps`, de los que salían porcentajes de la presentación. El pie del motor ahora es un solo renglón con `end_time`, `exited`, `remaining`, `clogged` y `wall_seconds`: el estado final, por qué terminó (el criterio de atasco corta la corrida, así que vive en el motor) y el tiempo de reloj, que no se puede medir desde afuera. Ya no se escriben `steps`, `events`, `agent_steps`, `switches`, `isolated_unrelaxed_steps`, `bound_violations` ni `max_speed`. Siguen en `Summary` solo para las pruebas del híbrido y el avance por stderr; EDMD y el híbrido no cambian. `read_run` toma como pie los renglones `#` posteriores a la cabecera, así que también lee las corridas anteriores.

## Verificación del motor (01/12)

- **Equivalencia con el TP5:** con A = 0 y visibilidad total, el motor reproduce exactamente las salidas, los cambios de modo y el fin de la corrida del motor del TP5. Se probó con TSDMD, EDMD e híbrido (N = 40 en 12 m), con TSDMD e híbrido (N = 60 en 50 m, incluida una corrida trabada) y con TSDMD (N = 500 hasta 200 s).
- **Pruebas** (`cpp/tests/test_navigation.cpp` y `test_collision.cpp`):
  - fuerza social: valor, tercera ley, corte, pared, suma con el resorte en contacto;
  - choque frontal con fuerza social a 1,5 m/s: no se tocan y el rebote es elástico;
  - visibilidad, reflexión (incluida una esquina) y manada (p = 1, 0,5 y 0, sincronía y radio);
  - estado inicial;
  - corrida chica: cada salida tiene antes su `seen`;
  - criterio de atasco con agentes que buscan.
- Las pruebas también pasan con los sanitizadores de memoria y de comportamiento indefinido. El post-proceso tiene sus pruebas en `python/tests`.

## Pilotos (01/12)

N = 500, dt = 2 ms, en `experiments/raw/piloto/` (sin versionar).

| Caso | t_evac | Tiempo de reloj |
|---|---|---|
| A = 0 (TP5), semillas 401 y 402 | 1034 y 1029 s | 16 y 13 s |
| A = 2000 N, semillas 401 y 402 | 236 y 256 s | 7 y 10 s |

- Con A = 2000 N el caudal se multiplica por ~4: J/d ≈ 2,6 p/(m·s), por encima del rango experimental de 1,25 a 2 [T06, p. 22]. El A del estudio 1 queda entre 0 y 2000 N.
- **Inferencia:** la fuerza social separa a los agentes antes del contacto, y sin contacto no hay fricción ni arcos.

### La trampa de la memoria

d_vis = 7 m, A = 2000 N, semillas 401 a 403, corte a los 1500 o 3000 s:

| Variante | Salen (de 500) | Última vez que alguien ve la puerta | t90 |
|---|---|---|---|
| Con memoria, p = 0,2 | 48–137 | 46–181 s | — |
| Con memoria, p = 0,5 | 44–335 | 10–72 s | — |
| Con memoria, p = 0,8 | 49–176 | 12–33 s | — |
| Con memoria y ruido de ±0,5 rad (η = 0,16 en la escala del TP2), p = 0,5 | 47–429 | 18–101 s | — |
| Sin memoria, p = 0 | 491–496 | 2219–2636 s | 418–456 s |
| Sin memoria, p = 0,2 | 494–497 | 1192–1380 s | 308–358 s |
| Sin memoria, p = 0,5 | 500 | 632–804 s | 215–281 s |
| Sin memoria, p = 0,8 | 84–345 | 73–233 s | — |
| Sin memoria, p = 1 | 49–178 | 11–32 s | — |

- **Mecanismo**, visto en los cuadros de la semilla 401 con p = 0,5 y memoria:
  - Desde los ~100 s, 165 agentes que nunca vieron la puerta quedan casi quietos (0,01–0,02 m/s) en la esquina inferior izquierda, a 25 m de la puerta.
  - Los de adelante reflejan su dirección, pero los de atrás siguen apuntando a la esquina y los empujan.
  - En cada revisión, la regla devuelve a todos hacia el promedio del grupo.
- Con memoria, el consenso del grupo es absorbente para cualquier p > 0, y la manada termina en una pared o una esquina. Es lo que el paper anticipa para la manada pura [B26, p. 3].
- Sin memoria, cada agente conserva el peso (1 − p) de su dirección propia. Hay un óptimo intermedio y una transición a la trampa para p alto.
- **Animación:** `scripts/anim_memoria.py` corre las dos variantes con la semilla 401 y p = 0,5, y escribe `experiments/raw/memoria/memoria_vs_fija.mp4` (con `--comparar` compara otro par). Muestra lado a lado las direcciones deseadas de los que buscan la puerta, más las curvas de agentes adentro y de agentes sin ver la puerta. Para eso, cada renglón de los cuadros lleva ahora la dirección propia (`ex ey`, 0 0 si el agente ve la puerta). La dinámica no cambia: las dos corridas reproducen los pilotos. `memoria_esquina.png` amplía la esquina a los 30, 60 y 150 s.
- **Polarización de la manada atrapada** (semilla 401, t = 150 y 400 s): los 165 apuntan hacia la esquina, con la mediana de e a −139° y una polarización de las direcciones deseadas de 0,93. Como están casi quietos, la polarización con la dirección de la velocidad da 0,07–0,14. **A revisar para el estudio 2:** con la velocidad, una manada trabada parece desordenada.

## Validaciones numéricas (02/12)

TSDMD, N = 500, A = 2000 N (el mayor del estudio 1) y visibilidad total. Se repitieron el 07/12 en esta computadora (ver "Corridas finales en esta computadora"), y las tablas son de esa tanda; las conclusiones no cambiaron. Cada tabla usa las mismas 10 semillas en todas sus filas, y las diferencias son pareadas (misma semilla), con el intervalo del 95 % de la t de Student. Los valores son media ± desvío estándar entre realizaciones. Ninguna corrida quedó trabada.

### Paso temporal: dt = 2 ms

`scripts/run_dt.py`, `scripts/resumen_dt.py`, `experiments/results/dt.csv`; semillas 201 a 210. Mismo diseño y mismo criterio que en el TP5: el mayor dt cuyo resultado no difiera significativamente del de 0,5 ms.

| dt | J/d (p/(m·s)) | J/d − J/d(0,5 ms), IC 95 % | t90 (s) | t90 − t90(0,5 ms), IC 95 % |
|---|---|---|---|---|
| 2 ms | 2,85 ± 0,11 | +0,00 ± 0,09 | 200 ± 8 | −1 ± 6 |
| 1 ms | 2,81 ± 0,12 | −0,03 ± 0,09 | 202 ± 8 | +1 ± 7 |
| 0,5 ms | 2,84 ± 0,08 | referencia | 201 ± 5 | referencia |

- Ninguna diferencia es significativa, así que se mantiene **dt = 2 ms**. Con A = 0 vale el test del TP5.
- El test no incluye la búsqueda ni la manada. **Inferencia:** no cambian el dt admisible, porque lo fija el contacto (0,1·√(m/k) ≈ 2,2 ms para el agente más liviano [T05, p. 19]) y la manada se revisa cada Δt_d, que no depende del dt.
- Con la definición acordada (pendiente entre el 10 % y el 90 % de las salidas), J/d con A = 2000 N es 2,8 p/(m·s). El 2,6 de los pilotos corresponde a N/(t_evac·d).

### Corte de la fuerza social: 1 m

`scripts/run_corte.py`, `scripts/resumen_corte.py`, `experiments/results/corte.csv`; semillas 211 a 220, dt = 2 ms.

| Corte | J/d (p/(m·s)) | J/d − J/d(2 m), IC 95 % | t90 (s) | t90 − t90(2 m), IC 95 % |
|---|---|---|---|---|
| 1 m | 2,86 ± 0,09 | +0,09 ± 0,11 | 199 ± 7 | −5 ± 8 |
| 2 m | 2,78 ± 0,11 | referencia | 204 ± 8 | referencia |

- Ninguna diferencia es significativa, así que se mantiene el corte en **1 m**. Con 2 m cada corrida tardó cerca del doble (13 a 16 s contra 7 a 8 s, de a 7 en paralelo, en la tanda del 02/12).

## Abierto: memoria de la dirección propia

El grupo había decidido usar memoria. Con los pilotos, la memoria deja trabada a la manada con cualquier p, y el barrido de p no tendría resultados.

**Diagnóstico.** Con memoria, la regla es un Vicsek sin ruido: el consenso no se deshace, y p solo fija cuánto tarda en formarse. Lo único que dice "por acá no" es la reflexión, y la sienten solo los que tocan la pared. En la revisión siguiente, la regla los devuelve al promedio de sus vecinos. Esos vecinos están trabados, pero su dirección deseada apunta a la esquina y pesa lo mismo que la de uno que camina. El ruido (giros de hasta ±0,5 rad por revisión) no alcanzó.

El grupo pidió probar dos variantes que mantienen la memoria (02/12). Las dos son **inferencia** nuestra, no están en [B26], y el motor las admite como opciones:

- **A: frustración** (`--herd-frustration v_min`). En cada revisión, el que no ve la puerta y se desplazó menos que v_min Δt_d desde la revisión anterior sortea una dirección propia nueva, como al principio. No se aplica al que se reflejó en ese intervalo, porque al darse vuelta frena. Generaliza "cambia de dirección al llegar a una pared" a una pared de gente. v_min = 0,1 v_d = 0,15 m/s: los atrapados van a 0,01–0,03 m/s y los que caminan, cerca de 1,5 m/s.
- **B: marcha** (`--herd-motion 1`). ⟨e_j⟩ es el versor de la suma de los desplazamientos de los vecinos desde la revisión anterior, así que pesa más el que se mueve. Con memoria, la dirección propia es el versor del desplazamiento propio, o la e anterior si se reflejó o si no se movió. Es el Vicsek del TP2 con la marcha real: uno ve hacia dónde camina el otro, no hacia dónde quiere ir. Se prueba con y sin frustración.
- Sin estas opciones, el motor reproduce exactamente los pilotos anteriores (seen y exit idénticos con la semilla 401, p = 0,5, con y sin memoria).
- Pilotos: `scripts/piloto_memoria.py`.

**Pilotos del 02/12.** N = 500, A = 2000 N, d_vis = 7 m, semillas 401–403, corte a los 1500 s. "—" quiere decir que no salió el 90 %. B_sin es la marcha sin frustración.

| p | fija | memoria | A | B | B_sin |
|---|---|---|---|---|---|
| 0 | 418–456 | (= fija) | 399–421 | 259–323 | 208–279 |
| 0,2 | 308–358 | — — — | 712, 727, — | 195–250 | 189–221 |
| 0,5 | 215–281 | — — — | 203, 213, — | 192–239 | 192–234 |
| 0,8 | — — — | — — — | — — — | 189–219 | 185–225 |
| 1 | — — — | (= fija) | — — — | 186–220 | 186–220 |

t90 en s. En B y B_sin salen los 500 en todas las corridas.

- **A no resuelve la trampa.** El sorteo entra con peso 1 − p, y las direcciones deseadas de los vecinos trabados siguen arrastrando con peso p. Con p = 0,8 sale la misma cantidad que con memoria, aunque las corridas difieren desde los 2 s. Con p = 0,2 es peor que la fija.
- **B la resuelve, y sin frustración también.** Con la marcha, el que está quieto casi no pesa. Además, un agente que empuja contra una pared se desliza a lo largo de ella, y su dirección propia pasa a ser la del deslizamiento. **Inferencia:** la manada sigue las paredes y llega a la zona de la puerta.
- **Pero B cambia el fenómeno:**
  - Con p = 0, sin manada, el t90 ya baja de 418–456 s (fija) a 208–279 s (B_sin): seguir las paredes es una estrategia de búsqueda mejor que reflejarse.
  - Con p = 1 no hay trampa, y el t90 baja con p y se satura desde p ≈ 0,2. No hay un óptimo intermedio.
  - Con la fija aparecen el óptimo y la trampa de la manada pura, como en [B26, p. 4].

## Modelo de manada: Vicsek con versores de las velocidades y paredes (02/12)

Propuesta del grupo del 02/12 para los agentes que todavía no ven la puerta. Reemplaza a "Dirección propia y reflexión" y a "Manada", y deja sin efecto la discusión de la memoria. Parisi lo aprobó el 03/12 (ver [consigna.md](consigna.md)). Implementado en el motor como `--herd-model vicsek` (02/12), sin borrar la regla de Helbing ni sus variantes.

### Regla

- **Manada:** la dirección deseada es la de la suma de los versores de las velocidades de los agentes que ve, más un ruido. Es el Vicsek del TP2 [T02, p. 42] con las velocidades, que es lo que un agente puede observar, en lugar de las direcciones deseadas.
- **Vecinos:** los agentes adentro de la sala a menos de d_vis entre centros. d_vis pasa a ser la única distancia de percepción: puerta, paredes y vecinos. Desaparece R = 5 m.
- **Versores de las velocidades** (decisión del grupo, 03/12): todos pesan uno, como en el Vicsek del TP2. Lo sugirió Parisi el 03/12.
  - El 02/12 el grupo había elegido sumar las velocidades, para que el que está trabado casi no pesara: la idea de la variante B.
  - Con versores no aparece la trampa de la esquina (ver "Pilotos con versores"), así que se adoptaron.
  - **Inferencia:** lo que evita la trampa es la regla de las paredes. Nadie apunta hacia una pared que ve, así que nadie empuja contra una esquina.
- **Pánico:** lo representa el ruido η. Desaparece p (decisión del grupo).
- **Paredes** (decisión del grupo, 02/12). La dirección deseada es la más cercana a la de Vicsek que no tenga componente hacia ninguna pared (o marco de la puerta) que el agente ve, es decir, a menos de d_vis de su centro. Con una sola pared es deslizar: se anula la componente normal y sigue en paralelo. Si la manada va hacia adentro de la sala, se despega. El grupo eligió deslizar en lugar de la proyección recomendada (ver [recomendaciones-modificadas.md](recomendaciones-modificadas.md)).
  - La dirección deseada cambia de golpe al ver la pared. La velocidad la sigue con τ, así que el agente avanza todavía v_n τ ≤ v_d τ = 0,75 m hacia la pared y queda caminando en paralelo entre d_vis − 0,75 m y d_vis de ella.
  - **Esquinas:** no hace falta una regla aparte. Al llegar a la pared nueva, la paralela que vuelve hacia la anterior apunta a una pared que ve, así que la única permitida es la que se aleja de la esquina.
  - **Llegada de frente:** entre las dos paralelas, la más alineada con su velocidad.
  - **Si ninguna dirección evita todas las paredes que ve** (solo con d_vis > 25 m, cuando ve paredes opuestas), se dejan de contar las más lejanas hasta que alguna la evite. Ejemplo: con d_vis = 35 m, un agente en (16, 34) m vería las cuatro paredes sin ver la puerta (a 35,3 m).
  - Se aplica en cada paso (como la vista de la puerta); la dirección de Vicsek se revisa cada Δt_d.

### Supuestos del agente

Implementados tal como están; el grupo no los objetó (02/12).

- El agente se cuenta a sí mismo en la suma, como en Vicsek [T02, p. 42].
- Se usa la velocidad instantánea en el instante de la revisión. Alternativa: el desplazamiento desde la revisión anterior, como en la variante B.
- Ruido uniforme en [−ηπ, ηπ] con η ∈ [0, 1], la escala que usamos en el TP2 (decisión del grupo, 02/12), sorteado en cada revisión. Equivale a la de Vicsek, [−η_V/2, η_V/2] con η_V ∈ [0, 2π] [T02, p. 42], con η_V = 2πη. La revisión sigue siendo sincrónica cada Δt_d = 0,5 s.
- Los que ya ven la puerta cuentan como vecinos: así se transmite la información. Sin oclusión.
- Las paredes no se recuerdan: cuenta lo que el agente ve en ese instante. La puerta sí se recuerda.
- Si la suma de versores se anula, queda la dirección anterior.
- Estado inicial: dirección al azar con v_d, como hasta ahora.
- "No informados" son los que todavía no vieron la puerta. El estudio de agentes informados sigue afuera.

### Estudios

- **Estudio 1:** sin cambios. Usa visibilidad total, así que la manada no interviene. Las validaciones del dt y del corte siguen valiendo.
- **Estudio 2:** barrido de η con d_vis = 7 m, en lugar del barrido de p.
- **Estudio 3:** barrido de d_vis, con η = 0 y con un η elegido en el estudio 2, en lugar de p = 0 y el p óptimo.

### A mirar con los primeros pilotos

Anotado antes de las corridas; el resultado de los pilotos está más abajo.

- **Polarización:** si los agentes recorren el perímetro en un mismo sentido, las velocidades de paredes opuestas se cancelan, y la polarización del TP2 puede dar baja con la manada ordenada.
- **Estudio 3 con η = 0:** deslizando por las paredes y doblando las esquinas, un agente pasa frente a la puerta en menos de una vuelta para cualquier d_vis. El tiempo de búsqueda podría depender poco de d_vis.
- **Choque de frente con η = 0:** dos grupos que se cruzan sobre una pared se frenan. Si la suma de velocidades se anula, cada uno mantiene su dirección y podrían quedar trabados.

### Pilotos con la suma de velocidades (02/12)

Corridas con la regla del 02/12, que sumaba las velocidades. Desde el 03/12 se usan versores. Lo que dicen del carril, de la circulación y de la polarización local sigue valiendo con versores.

`scripts/piloto_vicsek.py`: N = 500, A = 2000 N, d_vis = 7 m, semillas 401–403, corte a los 1500 s, cuadros cada 1 s. Polarizaciones local y global (del TP2): sus medias en los cuadros con al menos 20 agentes buscando.

η en la escala del TP2. Una primera tanda con la escala de Vicsek (η_V = 0, 1, 2, 4 y 2π, o sea η = 0; 0,16; 0,32; 0,64 y 1) es consistente con esta, y con η = 0 y η = 1 da las mismas corridas. Quedó en `experiments/raw/vicsek/escala-rad`.

| η | Salen (de 500) | t90 (s) | Búsqueda 90 % (s) | Polarización local | Polarización global |
|---|---|---|---|---|---|
| 0 | 500 | 202, 182, 220 | 124, 143, 153 | 0,96, 0,97, 0,97 | 0,91, 0,52, 0,94 |
| 0,25 | 500 | 207, 195, 223 | 186, 132, 209 | 0,93, 0,93, 0,94 | 0,90, 0,52, 0,92 |
| 0,5 | 493–498 | 354, 472, 531 | 335, 465, 525 | 0,77, 0,77, 0,78 | 0,64, 0,67, 0,71 |
| 0,75 | 432–446 | — | — | 0,41, 0,43, 0,42 | 0,25, 0,22, 0,22 |
| 1 | 184–200 | — | — | 0,15, 0,16, 0,16 | 0,05 |

Como referencia, con la regla de Helbing y la dirección propia fija: t90 de 418–456 s con p = 0 y de 215–281 s con p = 0,5.

- **Transición orden–desorden, como en el TP2.** Hasta η = 0,25 la manada está ordenada y salen todos en unos 200 s. Con η = 0,5 la polarización baja a 0,64–0,71 y el t90 sube a 350–530 s. Con η = 0,75 no llega a salir el 90 % en 1500 s. Con η = 1 cada uno cambia de rumbo al azar cada 0,5 s, la búsqueda es difusiva y en 1500 s sale menos del 40 %. Es el mismo orden que en el TP2: ordenado en 0,25, intermedio cerca de 0,5 y desordenado en 0,75. No aparece un η óptimo intermedio: el t90 empeora con el ruido.
- **Carril a d_vis de las paredes: confirmado.** La distancia mediana de los que buscan a la pared más cercana es de 6,5–7 m. La manada recorre el anillo y ve la puerta al pasar frente a ella. Con 113 buscando, la semilla 401 tarda una vuelta, unos 100 s, en volver a pasar.
- **Polarización con circulación: confirmado.** En la semilla 402 los que buscan giran en sentido antihorario alrededor de la sala. El parámetro de giro, ⟨(r̂ × v̂)_z⟩ con r medido desde el centro, da +0,9. Repartidos en varios lados del anillo, v_a cae a 0,08 entre los 60 y 75 s aunque el movimiento está ordenado. **Decisión del grupo (02/12): polarización local** (ver Observables). Con ella la semilla 402 da 0,97 con η = 0, igual que las otras, y la dispersión entre semillas baja a ±0,01. Con η = 1 la local no llega a 0, sino a 0,15: con n direcciones al azar, |Σ v̂|/n vale del orden de 1/√n, y cada uno ve unos pocos vecinos.
- **Choque de frente:** no se vio. En los pilotos la rapidez mediana de los que buscan se mantiene en 1,5 m/s.
- Con η ≥ 0,75 hace falta un t_max mucho mayor para medir t90.

### Pilotos con versores (03/12)

Los mismos pilotos (`scripts/piloto_vicsek.py`, con las mismas opciones), con las dos reglas y en la misma computadora. Las de suma se corrieron de nuevo porque en otra computadora las trayectorias difieren: con η = 0, el t90 da 192, 186 y 219 s, contra 202, 182 y 220 s en la tabla del 02/12. Los resultados de punto flotante dependen del compilador y del procesador, y la dinámica amplifica esas diferencias. En una misma computadora el motor es determinista: dos corridas iguales dan los mismos `exit` y `seen`. Las corridas están en `experiments/raw/vicsek/pilotos` (versores) y `experiments/raw/vicsek/suma`.

| η | Salen (suma / versores) | t90 (s), suma | t90 (s), versores | Búsqueda 90 % (s), suma | Búsqueda 90 % (s), versores |
|---|---|---|---|---|---|
| 0 | 500 / 500 | 192, 186, 219 | 196, 184, 252 | 124, 150, 153 | 116, 106, 175 |
| 0,25 | 500 / 499–500 | 203, 214, 225 | 199, 183, 211 | 191, 202, 210 | 106, 102, 133 |
| 0,5 | 495–499 / 496–499 | 354, 242, 575 | 209, 197, 270 | 338, 210, 532 | 169, 159, 249 |
| 0,75 | 435–466 / 426–460 | 1394, 1290, — | —, 1327, — | 1384, 1283, — | —, 1321, — |
| 1 | 174–180 / 175–183 | — | — | — | — |

- **No hay trampa ni atascos en la puerta.**
  - Ninguna corrida quedó trabada.
  - Al llegar a los 1500 s, ninguno de los que buscan está casi quieto (rapidez < 0,15 m/s = 0,1 v_d, el umbral de la variante A). La única excepción es un agente en una corrida de suma con η = 1.
  - Los que no salen con η ≥ 0,75 siguen caminando: la búsqueda es lenta, pero no hay trampa.
- **Atasco transitorio** con versores, η = 0 y semilla 403: a los 24 s, 81 de los que buscan están casi quietos. Se destraban y salen todos, con un t90 de 252 s, contra 219 s con la suma. Con la suma, el máximo fue de 33 agentes (semilla 403, a los 69 s). **Inferencia, sin mirar los cuadros:** puede ser el choque de frente anotado en "A mirar con los primeros pilotos".
- **La polarización local no cambia:** 0,96–0,97, 0,92–0,94, 0,75–0,77, 0,41–0,43 y 0,15, de η = 0 a η = 1, con las dos reglas.
- **Con versores, la búsqueda es más rápida cuando hay ruido.**
  - Con η = 0,25, el 90 % ve la puerta a los 102–133 s, contra 191–210 s con la suma.
  - Con η = 0,5, el t90 es de 197–270 s, contra 242–575 s.
  - El t90 empieza a crecer con η más tarde, aunque la polarización es la misma. Sigue sin haber un η óptimo.
  - **Hipótesis a verificar:** con versores, los de la cola de la puerta, lentos y apuntando hacia ella, pesan como uno que camina, y atraen a los que buscan cerca de ellos.

## Observables (acordados con la cátedra; ver consigna.md)

- **En todos los estudios:** población N(t) → t90, el instante de la salida número ⌈0,9 N⌉.
- **Estudio 1:** además, el caudal específico J/d, con J la pendiente entre el 10 % y el 90 % de las salidas.
- **Estudio 2:** polarización local de los que todavía no ven la puerta (decisión del grupo, 02/12) → su media en el estacionario. Para cada agente i que busca, φ_i = |Σ_j v̂_j| / n_i, sumando sobre los que también buscan a menos de d_vis de su centro, él incluido. Se usan versores porque la rapidez no es constante. φ(t) es el promedio de φ_i sobre los que tienen al menos un vecino (n_i ≥ 2); los que están quietos no cuentan. Es el v_a del TP2 calculado en la vecindad que usa la regla y con los mismos versores. A diferencia del global, da alto cuando la manada gira ordenada alrededor de la sala (`local_polarization` en `python/src/tpfanalysis/observables.py`). **Inferencia del agente, a confirmar:** cuentan como vecinos solo los que buscan, no los que ya ven la puerta, porque el observable es el de la manada.
- **Estudio 3:** agentes que todavía no vieron la puerta → tiempo de búsqueda, el instante en que la vio el 90 %. Se compara con t90.
- Las corridas en las que no sale el 90 % se informan aparte: trabadas, o con la manada atrapada al llegar a t_max.

## Corridas finales en esta computadora (07/12)

Pedido del usuario (07/12): correr de nuevo todos los estudios en esta computadora (Intel Core i7-1165G7), con el mismo motor (`cpp/` sin cambios desde el commit 7530798). Motivo: la presentación se rehízo y varias figuras (evoluciones temporales) necesitan los datos crudos, que no se versionan y estaban en otras computadoras. Además, así todos los estudios, el barrido extendido de A y las animaciones salen de una sola computadora.

- Se repiten el estudio 1 (con el diagnóstico de la puerta), el 2 (con el suyo) y las validaciones del dt y del corte: `make fuerza-social manada dt corte`.
- El estudio 3 no hace falta repetirlo: su tanda del 04/12 es de esta computadora (ver su sección de resultados).
- Los resultados de cada estudio se reemplazan por los de esta computadora. Los anteriores quedan en el historial de git.

## Búsqueda de vecinos de la manada: media vecindad (10/12)

- **Antes:** la manada (Vicsek y la regla de Helbing) recorría, para cada agente que no ve la puerta, su celda y las 8 de alrededor. Cuando ninguno de los dos ve la puerta, la distancia de un par se medía dos veces, una desde cada agente. El resultado era correcto (cada uno sumaba a cada vecino una vez), pero se repetía trabajo y no se aprovechaba la simetría, a diferencia del TP2 (`tp2-bandadas/cpp/src/neighbors.cpp`).
- **Ahora** (pedido del usuario): la manada usa la misma grilla que las fuerzas (`CellGrid`), con celdas de lado ≥ d_vis (o R) y la media vecindad del CIM del TP1. Cada par se mide una sola vez y cada uno le suma al otro lo que ve de él, si no ve la puerta. Queda un solo CIM en el motor.
- **Mismos vecinos:** una prueba nueva compara, con 150 agentes en varias celdas, la dirección de cada agente contra la que da comparar todos contra todos, con las dos reglas. Si se saca una de las celdas vecinas de la media vecindad, la prueba falla.
- **Las corridas no se repitieron** (pedido del usuario). Los resultados, las figuras y las animaciones de los estudios 2 y 3 son del motor del commit 7530798. Con la misma semilla, el motor nuevo suma los versores en otro orden: cambia el redondeo y, como la dinámica es caótica, las trayectorias se separan. Es lo mismo que pasa entre computadoras distintas; las medias deberían quedar dentro de las barras. El estudio 1 no cambia: con visibilidad total no hay manada, y la grilla de las fuerzas es la misma.

## Estudio 1: fuerza social

Diseño decidido por el grupo el 03/12, antes de las corridas.

### Objetivo

- **Calibrar A.** A no se mide en personas reales. Se elige el A con el que el caudal por la puerta se parece al medido.
- **Poner a prueba el A calibrado.** Con ese A se barre N de 100 a 1000, para ver si el caudal se mantiene constante, como se asume en condiciones normales [T06, p. 22]. Parisi anticipa que no (01/12).
- El A elegido es el de los estudios 2 y 3.
- No se busca un A óptimo: el caudal crece con A, así que el "óptimo" sería el A más grande.

### "Se parece al experimental"

- Quiere decir J/d dentro del rango experimental, de 1,25 a 2,0 p/(m·s) [T06, p. 22]. Con d = 0,8 m, son de 1,0 a 1,6 personas por segundo.
- Las fuentes de ese rango mezclan tres tipos de valores [T06, p. 23]:
  - normas: 1,33;
  - observaciones en subtes, estadios y seguridad contra incendios: de 1,25 a 1,92;
  - experimentos en cuellos de botella: de 1,77 a 1,97.
- Si cae más de un A en el rango, se elige el más cercano al centro (1,625). Es el que más margen tiene si J/d cambia con N. **Inferencia del agente:** el centro no está en las fuentes; es una regla nuestra.
- El rango es para condiciones normales. Con v_d = 1,5 m/s, nuestros agentes están en el límite de lo que [B26, p. 2] llama nervioso.

### Barrido de A

- A ∈ {0, 100, 250, 500, 750, 1000, 1500, 2000} N: los cinco de la propuesta, más tres en el medio, donde se espera el rango experimental.
- N = 500, visibilidad total, TSDMD, dt = 2 ms y sin cuadros.
- Diez semillas (301 a 310), las mismas en todos los A.
- J y t90 se promedian sobre las corridas que llegan al 90 % de las salidas. Las demás se informan aparte.
- `scripts/run_fuerza_social.py` y `scripts/resumen_fuerza_social.py` (`make fuerza-social`), con el resumen en `experiments/results/fuerza-social-a.csv`.

#### Resultados (07/12, esta computadora)

La tanda del 03/12, corrida en la computadora de Francisco, está en el commit 8af78f3. El A elegido no cambia; los valores se mueven dentro de los desvíos, y cambia cuántas corridas se traban.

| A (N) | Trabadas | Llegan al 90 % | J (personas/s) | J/d (p/(m·s)) | t90 (s) |
|---|---|---|---|---|---|
| 0 | 6/10 | 5 | 0,49 ± 0,04 | 0,61 ± 0,05 | 928 ± 55 |
| 100 | 5/10 | 8 | 0,57 ± 0,03 | 0,71 ± 0,04 | 792 ± 45 |
| 250 | 1/10 | 9 | 0,67 ± 0,04 | 0,84 ± 0,05 | 670 ± 43 |
| 500 | 0/10 | 10 | 0,89 ± 0,04 | 1,11 ± 0,05 | 504 ± 24 |
| 750 | 0/10 | 10 | 1,09 ± 0,05 | 1,36 ± 0,07 | 410 ± 19 |
| **1000** | 0/10 | 10 | 1,32 ± 0,07 | **1,66 ± 0,09** | 343 ± 19 |
| 1500 | 0/10 | 10 | 1,82 ± 0,06 | 2,27 ± 0,07 | 249 ± 8 |
| 2000 | 0/10 | 10 | 2,25 ± 0,07 | 2,82 ± 0,08 | 202 ± 6 |

J, J/d y t90 son la media ± el desvío entre las corridas que llegan al 90 % de las salidas.

- **A elegido: 1000 N.** Caen en el rango 750 N (1,36) y 1000 N (1,66), y 1000 N es el más cercano al centro (1,625).
- **J/d crece casi linealmente con A**, de 0,61 con A = 0 a 2,82 con A = 2000 N.
- **Con A chico, la puerta se traba.** Con A = 0 se trabaron 6 de 10 corridas; con A = 100 y 250 N, 5 y 1; desde A = 500 N, ninguna. Son los arcos con contacto y fricción del TP5. **Inferencia:** la fuerza social separa a los agentes antes del contacto y evita la fricción que sostiene los arcos.
- **Arco sin contacto con A = 2000 N, en la tanda del 03/12** (semilla 304; en esta computadora ninguna corrida con 2000 N se traba, y el mismo arco aparece desde 3000 N: ver el barrido extendido). Después de la salida 497, a los 231 s, quedan tres agentes quietos (velocidad cero) frente a la puerta hasta el corte, a los 531 s.
  - Dos están sobre los marcos de la puerta, en (24,59; 0,36) m y (25,41; 0,36) m. El tercero está entre ellos y más atrás, en (25,01; 0,83) m.
  - Ninguno toca a otro ni a la pared: los bordes quedan a 0,22 m entre agentes y a 0,15 m de los marcos.
  - La fuerza social sola equilibra la de deseo. Para el del medio, cada vecino lo empuja con A e^((r_i + r_j − d)/B) ≈ 2000 e^((0,41 − 0,62)/0,08) ≈ 130 N. Las dos componentes verticales suman 197 N, lo mismo que su fuerza de deseo, m v_d/τ = 65,9 kg · 1,5 m/s / 0,5 s = 198 N.
  - Sin ruido, el equilibrio es permanente. No afecta a t90 ni a J/d, que se miden antes, pero sí al tiempo de la última salida.
  - **Inferencia:** pasa al final porque no queda nadie atrás que empuje.

#### El caudal no crece con A indefinidamente (06/12, reemplazado por el barrido extendido)

Corridas exploratorias de Franco en la computadora del grupo, fuera del barrido del estudio, con las mismas 10 semillas, N = 500 y visibilidad total (`experiments/raw/exploracion-a`, sin versionar), hechas para contestar si existe un A óptimo:

| A (N) | Trabadas | J/d (p/(m·s)) | t90 (s) |
|---|---|---|---|
| 2000 | 1/10 | 2,86 ± 0,07 | 199 ± 5 |
| 3000 | 0/10 | 3,43 ± 0,08 | 168 ± 4 |
| 5000 | 8/10 | 3,11 ± 0,08 | 184 ± 4 |

- **Hay un óptimo, y cae fuera del rango barrido.** Con A = 3000 N el caudal es máximo, el t90 mínimo y no se traba ninguna corrida; con 5000 N las tres cosas empeoran. Las diferencias son de varias veces el desvío.
- **No cambia la calibración:** el óptimo da J/d = 3,43, un 70 % por encima del techo de la banda experimental. No se busca el A que más caudal da, sino el que reproduce el caudal medido.
- **Con A = 5000 N, 8 de 10 corridas terminan con exactamente 2 agentes adentro**, después de que salieron los otros 498. Es el arco sin contacto documentado con A = 2000 N, ahora en el 80 % de las corridas.
- El barrido extendido del 07/12 (abajo) reemplaza a estas corridas: ubica el óptimo y verifica el mecanismo de las trabadas.

#### Barrido extendido de A, para el apéndice (diseño del 07/12, antes de las corridas)

Pedido del usuario (07/12): como el estudio 1 no busca el A óptimo sino el calibrado, el óptimo va al apéndice, con un barrido más extenso que el exploratorio de arriba.

- Mismo sistema y opciones que el barrido de A: N = 500, visibilidad total, TSDMD, dt = 2 ms, t_max = 4000 s, semillas 301 a 310.
- A ∈ {2250, 2500, 2750, 3000, 3250, 3500, 3750, 4000, 4500, 5000, 6000, 8000, 10 000} N. Con paso de 250 N donde las corridas exploratorias ubican el máximo (entre 2000 y 5000 N), y más espaciado después, para ver la caída.
- Se suma a los 8 valores del barrido de A en una sola curva, toda corrida en esta computadora (ver "Corridas finales", abajo).
- **Óptimo:** el A de mayor J/d medio. Para cada A, la diferencia pareada de J/d con el óptimo (misma semilla, intervalo del 95 %) dice cuáles no se distinguen de él; se informa ese rango, no solo un valor.
- `scripts/run_fuerza_social_extendido.py` y `scripts/resumen_fuerza_social_extendido.py`, con el resumen en `experiments/results/fuerza-social-a-extendido.csv`.

#### Barrido extendido de A: resultados (07/12)

Las filas desde 2000 N; las de menos son las del barrido de A de arriba (las mismas corridas).

| A (N) | Trabadas | J/d (p/(m·s)) | J/d − J/d(3250 N), IC 95 % | t90 (s) |
|---|---|---|---|---|
| 2000 | 0/10 | 2,82 ± 0,08 | −0,62 ± 0,07 | 202 ± 6 |
| 2250 | 0/10 | 3,04 ± 0,07 | −0,40 ± 0,05 | 188 ± 4 |
| 2500 | 0/10 | 3,23 ± 0,10 | −0,21 ± 0,07 | 177 ± 5 |
| 2750 | 0/10 | 3,40 ± 0,10 | −0,04 ± 0,09 | 170 ± 5 |
| 3000 | 1/10 | 3,41 ± 0,10 | −0,03 ± 0,09 | 169 ± 4 |
| 3250 | 0/10 | 3,44 ± 0,08 | referencia | 168 ± 4 |
| 3500 | 1/10 | 3,41 ± 0,06 | −0,03 ± 0,09 | 169 ± 3 |
| 3750 | 2/10 | 3,39 ± 0,08 | −0,05 ± 0,07 | 169 ± 4 |
| 4000 | 6/10 | 3,39 ± 0,09 | −0,05 ± 0,07 | 169 ± 4 |
| 4500 | 6/10 | 3,22 ± 0,04 | −0,22 ± 0,07 | 178 ± 3 |
| 5000 | 10/10 | 3,14 ± 0,07 | −0,30 ± 0,09 | 182 ± 4 |
| 6000 | 10/10 | 2,89 ± 0,10 | −0,55 ± 0,09 | 197 ± 6 |
| 8000 | 10/10 | 2,51 ± 0,05 | −0,93 ± 0,07 | 225 ± 4 |
| 10000 | 10/10 | 2,30 ± 0,05 | −1,14 ± 0,07 | 245 ± 5 |

- **Óptimo: A = 3250 N, con J/d = 3,44 ± 0,08 p/(m·s) y t90 = 168 ± 4 s.** De 2750 a 4000 N, J/d no se distingue del óptimo con la diferencia pareada: es una meseta. Fuera de ella, todas las diferencias son significativas.
- **No cambia la calibración:** el máximo queda un 72 % por encima del techo de la banda experimental (3,44 contra 2,0). Se busca el A que reproduce el caudal medido, no el que más caudal da.
- **Después de la meseta, el caudal baja:** 3,14 con 5000 N y 2,30 con 10 000 N, mientras t90 sube de 168 a 245 s.
- **Trabadas al final.** Desde 3000 N hay corridas que terminan con exactamente 2 agentes adentro, después de que salieron los otros 498: 1 de 10 con 3000 y 3500 N, 2 con 3750 N, 6 con 4000 y 4500 N, y todas desde 5000 N. Con 8000 N quedan 2 o 4 agentes, y con 10 000 N, de 3 a 14. Todas llegan antes al 90 % de las salidas, así que no afectan a J/d ni a t90.
- **Mecanismo, verificado en una corrida** (A = 5000 N, semilla 301, cuadros cada 5 s):
  - Los dos que quedan están quietos frente a la puerta, uno contra cada marco, y no se tocan: sus bordes quedan a 0,26 y 0,28 m de los marcos y a 0,35 m entre sí.
  - Esa distancia al marco es la separación a la que la fuerza social del marco iguala a la de deseo: g* = B ln(Aτ/(m v_d)) = 0,08 m · ln(5000 N · 0,5 s / (61,8 kg · 1,5 m/s)) = 0,26 m, para el agente de 0,189 m. La repulsión mutua no deja a ninguno correrse hacia el centro de la puerta.
  - Sin contacto no hay fricción que disipe y, sin ruido, el equilibrio es permanente. Es el arco sin contacto de la tanda del 03/12 con 2000 N.
  - **Inferencia:** g* crece con ln A, así que con A más grande el equilibrio se arma con más gente todavía adentro (de 3 a 14 con 10 000 N).
- **Cómo se informa:** en el apéndice de la presentación (pedido del usuario, 07/12), con J/d y t90 de 0 a 10 000 N, la banda experimental y el óptimo marcado. Las trabadas se cuentan oralmente (`presentacion/GUION.md`).

### Barrido de N

- A = 1000 N y N de 100 a 1000, de a 100, en la misma sala de 50 m: la densidad inicial va de 0,04 a 0,4 agentes/m². Decisión del grupo, 03/12.
- Las mismas diez semillas, así que N = 500 repite las corridas de A = 1000 N.
- Se pasaron de cinco a diez valores de N porque cada corrida tarda segundos y lo que hay que mostrar es la forma de J/d(N).
- Mismos scripts; el resumen está en `experiments/results/fuerza-social-n.csv`.

#### Resultados (07/12, esta computadora)

| N | Trabadas | J (personas/s) | J/d (p/(m·s)) | t90 (s) |
|---|---|---|---|---|
| 100 | 0/10 | 1,85 ± 0,09 | 2,32 ± 0,11 | 55 ± 1 |
| 200 | 0/10 | 1,73 ± 0,12 | 2,16 ± 0,15 | 108 ± 7 |
| 300 | 0/10 | 1,60 ± 0,05 | 2,00 ± 0,06 | 169 ± 5 |
| 400 | 0/10 | 1,41 ± 0,05 | 1,76 ± 0,07 | 255 ± 11 |
| 500 | 0/10 | 1,32 ± 0,07 | 1,66 ± 0,09 | 343 ± 19 |
| 600 | 0/10 | 1,31 ± 0,06 | 1,64 ± 0,07 | 420 ± 16 |
| 700 | 0/10 | 1,27 ± 0,04 | 1,59 ± 0,04 | 504 ± 11 |
| 800 | 0/10 | 1,19 ± 0,07 | 1,49 ± 0,09 | 609 ± 33 |
| 900 | 0/10 | 1,19 ± 0,05 | 1,49 ± 0,06 | 686 ± 29 |
| 1000 | 0/10 | 1,15 ± 0,04 | 1,44 ± 0,05 | 787 ± 28 |

- **El caudal no es constante: baja con N**, de 2,32 p/(m·s) con N = 100 a 1,44 con N = 1000, un 38 % menos. Con N = 100 y 200 queda por encima del rango experimental, y con N = 300, en su borde (2,00 ± 0,06). Es lo que anticipó Parisi. Ninguna corrida se trabó (en la tanda del 03/12, una con N = 700 y otra con N = 900).
- **No es falta de cola.** `scripts/puerta_fuerza_social.py` corre de nuevo esas corridas con cuadros cada 0,5 s y mira a los agentes adentro a menos de 2 m del centro de la puerta, entre el 10 % y el 90 % de las salidas. Hay al menos 9 en todos los cuadros, incluso con N = 100, así que la puerta está siempre saturada (`experiments/results/fuerza-social-puerta.csv`):

| N | Agentes a menos de 2 m (mediana) | Tocan a otro agente | Hueco mediano al vecino más cercano | Rapidez mediana |
|---|---|---|---|---|
| 100 | 23 | 5 % | +5,7 cm | 0,24 m/s |
| 200 | 31 | 42 % | +0,2 cm | 0,13 m/s |
| 300 | 33 | 69 % | −0,4 cm | 0,09 m/s |
| 500 | 34 | 87 % | −1,0 cm | 0,06 m/s |
| 1000 | 36 | 96 % | −1,8 cm | 0,05 m/s |

- **Mecanismo.**
  - Con pocos agentes, la fuerza social los mantiene separados frente a la puerta (casi nadie se toca) y pasan rápido.
  - Con muchos, la multitud que empuja desde atrás vence a la repulsión: se comprimen, se tocan, aparece la fricción y la cola casi se frena.
  - La fuerza social actúa como un lubricante que se pierde con la presión, y la presión crece con la cantidad de gente que espera.
  - **Inferencia:** por eso no sirve para reproducir un caudal constante. El A calibrado con N = 500 da un caudal realista solo desde N = 300, que queda en el borde del rango. Que ningún A fijo lo logre es lo que anticipó Parisi; acá se midió solo con A = 1000 N.

## Estudio 2: manada

Diseño decidido por el grupo el 03/12, antes de las corridas.

### Objetivo

- Ver cómo el ruido η (pánico o desorientación) desarma a la manada de los que todavía no ven la puerta: la transición orden–desorden del TP2.
- Ver cómo eso cambia la búsqueda de la puerta y la evacuación.
- Con este modelo, la pregunta "¿hay un p óptimo?" de la propuesta pasa a ser "¿cuánto ruido aguanta la manada antes de que la búsqueda se desarme?". En los pilotos no apareció un η óptimo.

### Hipótesis (antes de las corridas)

- **Polarización:** alta hasta η ≈ 0,25, cae cerca de 0,5 y queda en ~0,15 con η = 1. Con pocos vecinos el promedio de direcciones al azar no se anula.
- **Búsqueda:**
  - Con poco ruido, la manada recorre el anillo a d_vis de las paredes y ve la puerta al pasar.
  - Con mucho ruido, la búsqueda es una caminata al azar: del orden de miles de segundos.
- **La puerta tapa el efecto de la manada con poco ruido.**
  - Con A = 1000 N y visibilidad total, el t90 es de 338 s.
  - En los pilotos, el 90 % ve la puerta en 100–175 s con η = 0.
  - **Hipótesis:** el t90 queda casi plano mientras la búsqueda sea más rápida que la puerta. Por eso se mide también el tiempo de búsqueda.

### Corridas

- η de 0 a 1 de a 0,05 (21 valores), con N = 500, A = 1000 N (estudio 1), d_vis = 7 m, TSDMD y dt = 2 ms.
- Semillas 301 a 310, las del estudio 1. Cada corrida tiene las mismas posiciones iniciales que su par con visibilidad total.
- t_max = 10 000 s, para que todos los η lleguen al 90 % de las salidas. Extrapolando los pilotos, con η = 1 haría falta unos 8000 s. Que sea un tiempo absurdo para gente real es parte del resultado.
- Cuadros cada 1 s, comprimidos, para la polarización.
- `scripts/run_manada.py`.

### Observables

- **Población** → t90. Se usa t90 y no t100 porque, aun con η = 0,25, puede quedar un agente que no encuentra la puerta en 1500 s.
- **Agentes que todavía no vieron la puerta** → tiempo de búsqueda: el instante en que la vio el 90 %. Se agregó para que la puerta no tape el efecto de la manada.
- **Polarización local de los que buscan** → su media en el estacionario: desde los 20 s hasta que vio la puerta la mitad de los agentes (decisión del grupo, 03/12, mirando las curvas φ(t); ver Resultados).

### Resultados (07/12, esta computadora)

La tanda del 03/12, corrida en la computadora de Francisco, está en el commit a1566b3. `scripts/resumen_manada.py` (`make manada`), con el resumen en `experiments/results/manada.csv`. No se trabó ninguna corrida. Con η = 1, 3 de 10 no llegaron al 90 % de las salidas en 10 000 s, y sus valores son de las 7 que llegaron. Los valores son media ± desvío entre semillas; las diferencias son pareadas contra la misma semilla con visibilidad total (estudio 1, A = 1000 N, N = 500), con el intervalo del 95 %.

| η | Búsqueda 90 % (s) | t90 (s) | t90 − t90 con visibilidad total (s) | J/d (p/(m·s)) |
|---|---|---|---|---|
| 0 | 135 ± 33 | 323 ± 24 | −19 ± 22 | 1,76 ± 0,12 |
| 0,05 | 136 ± 37 | 314 ± 29 | −28 ± 21 | 1,82 ± 0,14 |
| 0,1 | 130 ± 29 | 317 ± 26 | −25 ± 13 | 1,79 ± 0,12 |
| 0,15 | 136 ± 33 | 324 ± 28 | −19 ± 18 | 1,79 ± 0,12 |
| 0,2 | 139 ± 35 | 332 ± 33 | −10 ± 23 | 1,76 ± 0,11 |
| 0,25 | 137 ± 30 | 314 ± 33 | −29 ± 17 | 1,85 ± 0,19 |
| 0,3 | 152 ± 42 | 313 ± 32 | −30 ± 21 | 1,85 ± 0,14 |
| 0,35 | 167 ± 42 | 311 ± 31 | −31 ± 19 | 1,84 ± 0,16 |
| 0,4 | 189 ± 54 | 309 ± 26 | −34 ± 12 | 1,88 ± 0,11 |
| 0,45 | 253 ± 75 | 312 ± 33 | −31 ± 27 | 1,86 ± 0,20 |
| 0,5 | 299 ± 74 | 335 ± 52 | −8 ± 36 | 1,75 ± 0,26 |
| 0,55 | 515 ± 322 | 549 ± 296 | +207 ± 206 |  |
| 0,6 | 527 ± 194 | 536 ± 193 | +193 ± 141 |  |
| 0,7 | 1348 ± 310 | 1354 ± 310 | +1011 ± 215 |  |
| 0,8 | 3007 ± 380 | 3013 ± 380 | +2671 ± 265 |  |
| 0,9 | 6540 ± 446 | 6546 ± 446 | +6203 ± 315 |  |
| 1 | 9380 ± 448 | 9386 ± 448 | +9044 ± 410 |  |

En `manada.csv` están los 21 valores de η. Con visibilidad total, J/d es 1,66 ± 0,09.

- **Se confirma que la puerta tapa a la manada.**
  - Hasta η = 0,45, el 90 % ve la puerta en 130–250 s, antes de que la cola se vacíe, y el t90 queda en 309–332 s.
  - Con η = 0,5 la búsqueda (299 s) termina apenas 36 s antes que el t90. Desde η = 0,55, la búsqueda es más lenta que la puerta y el t90 la sigue, unos segundos después.
  - Desde ahí crece muy rápido: de 549 s con η = 0,55 a 9386 s con η = 1.
- **Un poco de ruido evacúa más rápido que saber dónde está la puerta.**
  - Hasta η = 0,5, el t90 es menor que con visibilidad total en todos los valores. La diferencia es significativa en 8 de los 11: de 0,05 a 0,45, salvo 0,2. Con η = 0 (−19 ± 22 s) y con 0,5 no lo es.
  - La mayor es con η = 0,4: 34 ± 12 s menos, y J/d 0,22 ± 0,08 p/(m·s) mayor (+13 %).
  - **Cambio respecto de la tanda del 03/12:** allá solo eran significativas de 0,25 a 0,4. El η de menor t90 sigue siendo 0,4, el que pasó al estudio 3.
  - **Es el mecanismo del estudio 1.** `scripts/puerta_manada.py` aplica las medidas de `puerta_fuerza_social.py` a estas corridas y a las de visibilidad total con las mismas semillas (`experiments/results/manada-puerta.csv`).
    - Frente a la puerta hay la misma cantidad de agentes (33–34 a menos de 2 m), y la puerta sigue saturada hasta η = 0,4: hay menos de 4 en a lo sumo el 1 % de los cuadros.
    - Pero se tocan menos: el 87 % con visibilidad total, contra el 76 % con η = 0,25, el 75 % con 0,35 y el 76 % con 0,4. Las diferencias pareadas son de −11 ± 9, −12 ± 11 y −11 ± 7 puntos. Con η ≤ 0,2 y con 0,3 no son significativas.
    - La rapidez mediana frente a la puerta sube de 0,06 a 0,08 m/s.
    - **Inferencia:** si los que buscan llegan escalonados, hay menos gente empujando desde atrás, la cola está menos comprimida, hay menos fricción y fluye más. Es el mismo efecto que hace que J/d baje con N en el estudio 1.
    - Con η = 0,5 hay menos de 4 agentes frente a la puerta en el 16 % de los cuadros: la puerta deja de estar siempre saturada, y la búsqueda empieza a limitar.
- **Polarización** media en el estacionario:

| η | 0 | 0,1 | 0,2 | 0,3 | 0,4 | 0,5 | 0,6 | 0,7 | 0,8 | 0,9 | 1 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| φ | 0,93 | 0,95 | 0,94 | 0,91 | 0,83 | 0,76 | 0,64 | 0,48 | 0,31 | 0,19 | 0,16 |

  La transición orden–desorden es la del TP2: φ empieza a bajar cerca de η = 0,3 y cae más rápido entre 0,5 y 0,8. Con η = 1 queda en 0,16 y no en 0: cada uno ve pocos vecinos, y el promedio de pocas direcciones al azar no se anula.
- **Ventana del estacionario** (decisión del grupo, 03/12): desde los 20 s hasta que vio la puerta la mitad de los agentes.
  - En φ(t), el transitorio dura unos 20 s (40 revisiones).
  - Cuando quedan pocos buscando, φ sube: con menos vecinos, las direcciones al azar se cancelan menos. En la tanda del 03/12, con η = 1 llegaba a 0,45 a los 10 000 s.
  - En la tanda del 03/12, con otras ventanas (desde los 10 s, o hasta que la vio el 25 %), la media cambiaba menos de 0,015.

## Estudio 3: visibilidad

Diseño decidido por el grupo el 04/12, antes de las corridas.

### Objetivo

- Ver cómo la distancia de visibilidad cambia lo que limita la evacuación: encontrar la puerta o pasar por ella.
- Cada agente tarda un tiempo en ver la puerta (búsqueda) y otro en salir desde que la ve (cola y paso). Si la búsqueda termina mucho antes que t90, limita la puerta. Si t90 llega pocos segundos después de la búsqueda, la puerta queda ociosa esperando gente: limita la búsqueda. El **cruce** es el d_vis en el que la búsqueda pasa a ser más rápida que la puerta.
- d_vis es la única distancia de percepción del modelo (puerta, paredes y vecinos), así que al barrerla cambian las tres a la vez. **Inferencia:** con ρ = 500/(50 m)² = 0,2 m⁻², cada agente ve en promedio π d_vis² ρ vecinos: 0,6 con d_vis = 1 m y 31 con 7 m. Con d_vis chico la manada casi no actúa.

### Piloto (04/12)

`scripts/piloto_visibilidad.py`: N = 500, A = 1000 N, d_vis = 1, 2, 4, 20 y 35 m, η = 0 y 0,5, semillas 301 y 302, t_max = 10 000 s, sin cuadros. Tiempos en s; la fila de 7 m es la media del estudio 2. Ninguna corrida se trabó.

| d_vis | η = 0: búsqueda 90 % | η = 0: t90 | η = 0,5: búsqueda 90 % | η = 0,5: t90 |
|---|---|---|---|---|
| 1 m | 6113, 4939 | 6115, 4941 | 4275, 3916 | 4277, 3917 |
| 2 m | 394, 473 | 406, 481 | 2178, 1777 | 2181, 1779 |
| 4 m | 271, 251 | 294, 283 | 1110, 922 | 1114, 925 |
| 7 m (estudio 2) | 127 | 328 | 300 | 368 |
| 20 m | 20, 20 | 350, 342 | 27, 27 | 330, 358 |
| 35 m | 11, 11 | 370, 317 | 11, 11 | 323, 337 |

- Con η = 0 la búsqueda deja de limitar entre 4 y 7 m; con η = 0,5, entre 7 y 20 m.
- Con d_vis ≥ 20 m el t90 queda como con visibilidad total (338 ± 13 s, estudio 1): limita la puerta.
- Con d_vis = 4 m y η = 0, el t90 (283–294 s) es menor que con visibilidad total, como con η = 0,25–0,4 en el estudio 2.
- **Rareza con d_vis = 1 m:** η = 0 tarda más que η = 0,5, y con η = 0 salen solo 478 y 482 agentes en 10 000 s. Con cuadros cada 5 s (semilla 301, `experiments/raw/visibilidad/diagnostico`):
  - Ninguno de los que buscan está trabado: todos caminan a 1,5 m/s.
  - 22 agentes nunca ven la puerta, aunque cada uno aparece unas 130 veces a menos de 6 m de ella.
  - **Primera hipótesis, descartada:** que circularan apenas a más de d_vis de las paredes, donde no ven ni la pared ni la puerta. Su distancia a las paredes se reparte como la de los demás que buscan. El mecanismo está en Resultados.

### Corridas

- d_vis ∈ {1, 2, 3, 4, 5, 7, 10, 14, 20, 35, 56} m: los de la propuesta más 3, 5 y 14 m, cerca de los cruces del piloto (recomendación del agente, aceptada por el grupo). Los tres agregados se corrieron después de los demás, con el mismo motor y en la misma computadora.
- **η = 0 y η = 0,4** (decisión del grupo, 04/12): 0,4 es el de menor t90 del estudio 2 (307 ± 28 s), el análogo del "p óptimo" de la propuesta. El agente había recomendado 0,5 (ver [recomendaciones-modificadas.md](recomendaciones-modificadas.md)).
- N = 500, A = 1000 N, TSDMD, dt = 2 ms y semillas 301 a 310, las de los estudios 1 y 2.
- t_max = 20 000 s: en el piloto, con d_vis = 1 m y η = 0, el t90 llegó a 6115 s.
- Cuadros cada 1 s, comprimidos, para poder mirar después dónde están los que buscan.
- Con d_vis = 56 m todos ven la puerta desde el principio (la esquina más lejana está a 55,7 m): es la visibilidad total del estudio 1, y es la referencia de las comparaciones pareadas.
- Todas las corridas en esta computadora, incluidas d_vis = 7 m (repite el estudio 2) y 56 m: las trayectorias cambian de una computadora a otra.
- `scripts/run_visibilidad.py` y `scripts/resumen_visibilidad.py` (`make visibilidad`).

### Observables

- **Población** → t90.
- **Agentes que todavía no vieron la puerta** → tiempo de búsqueda, el instante en que la vio el 90 %. Se grafica junto con t90 en función de d_vis.
- Complementarios: el caudal específico J/d (si llega al del estudio 1, la puerta está saturada), la espera media desde que un agente ve la puerta hasta que sale, y la diferencia pareada de t90 con d_vis = 56 m.

### Hipótesis (antes de las corridas)

- Con η = 0, el cruce entre 4 y 7 m, como en el piloto.
- Con η = 0,4, un poco más arriba, cerca de 7 m: en el estudio 2, con d_vis = 7 m, la búsqueda fue de 203 s y el t90 de 307 s.
- Con d_vis ≥ 20 m, las dos curvas de t90 se juntan con la de visibilidad total: si se ve la puerta desde casi toda la sala, la manada no interviene.

### Resultados (tanda del 04/12, que vuelve a valer desde el 07/12)

**Historia de esta tanda.** Se corrió el 04/12 en esta computadora. El 06/12, Franco la rehízo en la computadora del grupo para que coincidiera con los estudios 1 y 2, que se habían corrido allá (tablas de esa tanda en el commit c6a65d3). El 07/12, el usuario pidió correr todo de nuevo en esta computadora, para poder rehacer las figuras con los datos crudos (ver "Corridas finales en esta computadora", arriba). Así vuelve a valer esta tanda: el motor no cambió y dos corridas repetidas el 07/12 (d_vis = 7 m, η = 0, semilla 303; d_vis = 3 m, η = 0,4, semilla 305) dan salidas idénticas a las del 04/12, salvo `wall_seconds`. `resumen_visibilidad.py` regenera el mismo `visibilidad.csv` del 04/12.

`scripts/resumen_visibilidad.py`, con el resumen en `experiments/results/visibilidad.csv`: 220 corridas. Valores: media ± desvío entre semillas. Δt90 es la diferencia de t90 con la misma semilla y d_vis = 56 m, con el intervalo del 95 %. Tiempos en s.

| d_vis (m) | Búsqueda 90 %, η = 0 | t90, η = 0 | Δt90, η = 0 | Búsqueda 90 %, η = 0,4 | t90, η = 0,4 | Δt90, η = 0,4 |
|---|---|---|---|---|---|---|
| 1 | 5531 ± 773 | 5533 ± 773 | +5197 ± 557 | 2787 ± 158 | 2789 ± 158 | +2453 ± 112 |
| 2 | 463 ± 98 | 473 ± 96 | +137 ± 70 | 1526 ± 134 | 1528 ± 134 | +1192 ± 101 |
| 3 | 333 ± 56 | 351 ± 53 | +15 ± 44 | 1058 ± 230 | 1065 ± 227 | +729 ± 155 |
| 4 | 276 ± 55 | 308 ± 47 | −27 ± 28 | 791 ± 162 | 798 ± 161 | +462 ± 122 |
| 5 | 252 ± 53 | 299 ± 47 | −37 ± 36 | 594 ± 208 | 604 ± 204 | +268 ± 151 |
| 7 | 135 ± 33 | 323 ± 24 | −12 ± 24 | 189 ± 54 | 309 ± 26 | −27 ± 18 |
| 10 | 96 ± 12 | 339 ± 12 | +3 ± 16 | 120 ± 29 | 324 ± 22 | −12 ± 15 |
| 14 | 32 ± 1 | 332 ± 9 (9 corridas) | −5 ± 13 | 41 ± 2 | 334 ± 9 | −2 ± 9 |
| 20 | 20 ± 0 | 341 ± 22 | +5 ± 13 | 24 ± 0 | 334 ± 11 | −2 ± 13 |
| 35 | 10 ± 0 | 336 ± 21 | +0 ± 13 | 11 ± 0 | 340 ± 15 | +4 ± 10 |
| 56 | 0 | 336 ± 17 | referencia | 0 | 336 ± 17 | referencia |

Caudal específico J/d (p/(m·s)) y espera media desde que un agente ve la puerta hasta que sale (s):

| d_vis (m) | J/d, η = 0 | Espera, η = 0 | J/d, η = 0,4 | Espera, η = 0,4 |
|---|---|---|---|---|
| 1 | 0,09 ± 0,02 | 3 ± 0 | 0,19 ± 0,01 | 3 ± 0 |
| 2 | 1,21 ± 0,23 | 10 ± 0 | 0,34 ± 0,03 | 5 ± 1 |
| 3 | 1,69 ± 0,27 | 19 ± 2 | 0,53 ± 0,19 | 10 ± 2 |
| 4 | 1,98 ± 0,17 | 31 ± 5 | 0,72 ± 0,18 | 17 ± 5 |
| 5 | 2,05 ± 0,15 | 55 ± 15 | 1,01 ± 0,34 | 27 ± 7 |
| 7 | 1,76 ± 0,12 | 129 ± 27 | 1,88 ± 0,11 | 98 ± 21 |
| 10 | 1,64 ± 0,07 | 160 ± 7 | 1,73 ± 0,13 | 136 ± 24 |
| 14 | 1,67 ± 0,05 | 165 ± 43 | 1,67 ± 0,05 | 172 ± 6 |
| 20 | 1,66 ± 0,13 | 190 ± 14 | 1,69 ± 0,07 | 183 ± 8 |
| 35 | 1,68 ± 0,11 | 194 ± 13 | 1,66 ± 0,08 | 193 ± 9 |
| 56 | 1,70 ± 0,11 | 198 ± 11 | 1,70 ± 0,11 | 198 ± 11 |

- **Corridas.**
  - Todas llegan al 90 % de las salidas, salvo una trabada (abajo).
  - Con d_vis = 1 m y η = 0, ninguna termina: a los 20 000 s quedan de 6 a 14 agentes que nunca vieron la puerta.
  - Con d_vis = 1 m y η = 0,4 salen todos, el último entre los 6080 y los 14 243 s.
  - Con d_vis = 56 m, las corridas con η = 0 y η = 0,4 son idénticas (mismos `exit` y `seen` en las 10 semillas): nadie busca, así que el ruido no interviene.
- **Una trabada:** d_vis = 14 m, η = 0, semilla 309.
  - Es un arco con contacto en la puerta. La última salida es a los 91 s, después de 119; el criterio la corta a los 391 s, con 381 adentro, todos viendo la puerta.
  - Los de adelante están quietos, se tocan entre sí (de 1 a 3 cm de superposición) y uno toca el marco izquierdo.
  - Con visibilidad total, la misma semilla no se traba. En la tanda del estudio 1 del 03/12, con A = 1000 N, también se trabaron una corrida con N = 700 y otra con N = 900; en la de esta computadora, ninguna.
  - **Inferencia:** es el arco del TP5, que la fuerza social hace raro pero no imposible. No se ve relación con d_vis.
  - Su t90 no entra en la tabla, y su espera media (165 ± 43 s en esa fila) solo cuenta las 119 salidas.
  - **Cómo se informa** (decisión del grupo, 04/12): en la presentación no se menciona, porque las figuras usan los promedios, que ya la excluyen. En el informe va en una nota al pie de la tabla o figura del estudio 3.
- **Qué limita.** Se compara la búsqueda del 90 % con el tiempo que necesita la puerta, el t90 con visibilidad total (336 s). **Cruce** (propuesta del agente, confirmada por el grupo el 04/12): el d_vis en que la búsqueda del 90 % iguala ese tiempo.
  - **η = 0:** el cruce cae cerca de 3 m (búsqueda de 333 ± 56 s). Con 1 y 2 m, el t90 llega a lo sumo 10 s después de la búsqueda: limita la búsqueda. Desde 7 m, la búsqueda termina unos 190 s o más antes, y el t90 es el de la puerta.
  - **η = 0,4:** el cruce cae entre 5 m (594 s) y 7 m (189 s). Hasta 5 m, el t90 llega a lo sumo 10 s después de la búsqueda.
  - **Con ruido hace falta ver más lejos para que la puerta pase a limitar.** Las dos curvas de búsqueda caen con d_vis, pero la de η = 0,4 queda arriba hasta 7 m. Desde 10 m el t90 no difiere del de visibilidad total con ningún η: las diferencias van de −12 a +5 s, y ninguna es significativa.
  - Hipótesis previas: para η = 0 se esperaba el cruce entre 4 y 7 m, con la lectura menos precisa del piloto. Para η = 0,4 se esperaba cerca de 7 m, y cae entre 5 y 7 m. Que desde 20 m se juntara con la visibilidad total se cumple, y ya desde 10 m.
- **Cerca del cruce se evacúa más rápido que con visibilidad total.**
  - Con η = 0, el t90 es de 299–308 s con d_vis = 4 y 5 m. La diferencia con visibilidad total es de −27 ± 28 s con 4 m (no significativa) y de −37 ± 36 s con 5 m (significativa por poco).
  - Con η = 0,4, en 7 m: −27 ± 18 s, significativa. Es el mismo resultado del estudio 2 con d_vis = 7 m (−31 ± 19 s).
  - J/d sube a 1,98–2,05 con η = 0 (4 y 5 m) y a 1,88 con η = 0,4 (7 m), contra 1,70 con visibilidad total.
  - **Inferencia:** es el mecanismo de los estudios 1 y 2. Si la gente llega a la puerta escalonada, a medida que la puerta la puede pasar, la cola se comprime menos y fluye más. El t90 es mínimo cuando la búsqueda termina un poco antes que la puerta.
- **J/d y la espera dicen quién espera a quién.**
  - Mientras limita la búsqueda, J/d mide a qué ritmo llega la gente, no la capacidad de la puerta: 0,09 p/(m·s) con d_vis = 1 m y η = 0.
  - La espera media sube de 3 s (d_vis = 1 m: casi nadie hace cola) a 198 s (visibilidad total).
- **d_vis = 1 m: la manada ordenada tarda el doble.** Con η = 0, la búsqueda del 90 % tarda 5531 s, contra 2787 s con η = 0,4. Mecanismo, con `scripts/orbitas_visibilidad.py` sobre la semilla 301 (cuadros cada 1 s; 10 agentes nunca ven la puerta en 20 000 s):
  - Recorren órbitas casi cuadradas, de lados rectos un poco inclinados respecto de las paredes, y al pasar frente a la puerta están a 2–3 m de la pared (`experiments/raw/visibilidad/diagnostico/orbitas.png`).
  - Desde los 500 s, su distancia a la pared más cercana se reparte casi igual que la de los demás que buscan: el 12 % de los cuadros a menos de 1 m y la mayoría entre 2 y 10 m. Casi nunca pasan por el centro: el 0,4 % de los cuadros a más de 10 m de las paredes.
  - Ejemplo, el agente 27 a los 1367 s:
    1. Llega casi de frente a la pared de abajo. La regla de paredes le da la dirección paralela (0°), pero la velocidad la sigue con τ, y el agente se mete hasta 0,37 m de la pared.
    2. La fuerza social de la pared lo empuja hacia afuera: la velocidad queda inclinada unos +9° (v_y = +0,22 m/s).
    3. En la revisión siguiente, la dirección de Vicsek es el versor de su propia velocidad: no tiene vecinos (con d_vis = 1 m, 0,6 en promedio) y no hay ruido. Como se aleja de la pared, la regla la permite.
    4. Sigue en línea recta a unos 7° de la pared: en x = 25 m está a casi 3 m, fuera del metro en que vería la puerta. En cada pared pasa lo mismo, y la órbita se repite durante miles de segundos.
  - **No hay choque:** no hay contacto con la pared. La fuerza de deseo solo puede frenar la componente normal de la velocidad hasta cero, porque e ya es paralela; lo que la invierte es la fuerza social de la pared [B26, p. 2]. Al agente 27 (radio 0,21 m), en el cuadro más cercano, con el centro a 0,37 m, lo empuja con A e^((r − d)/B) ≈ 1000 N · e^((0,21 − 0,37)/0,08) ≈ 135 N.
  - **Por qué solo con d_vis = 1 m:** la inercia mete al agente a lo sumo v_d τ = 0,75 m adentro de d_vis, si llega de frente.
    - Con d_vis = 1 m, su centro queda a 0,25 m de la pared, donde la fuerza social de la pared es grande.
    - Con d_vis ≥ 2 m queda a más de 1,25 m: frena antes de que la pared lo empuje y desliza en paralelo, dentro de la distancia a la que ve la puerta.
    - Un agente que busca, sin otro a menos de 0,3 m, tiene el borde a menos de 0,3 m de una pared en el 1,37 % de los cuadros con d_vis = 1 m, y en el 0,16 % con d_vis = 2 m (η = 0, semilla 301).
  - **Por qué el ruido ayuda:** con η > 0 la inclinación no se conserva, y tarde o temprano el agente pasa a menos de 1 m de la puerta.
  - **Inferencia:** es un efecto del modelo determinista con d_vis menor que el recorrido de frenado, no de la manada (casi no hay vecinos).
- **Coherencia con los estudios 1 y 2,** corridos en esta computadora el 07/12:
  - Con d_vis = 7 m, η = 0 y η = 0,4: búsqueda, t90 y J/d **exactamente** iguales a los del estudio 2 (135 ± 33 y 323 ± 24 s; 189 ± 54 y 309 ± 26 s), hasta el último decimal. Es la verificación que el 04/12 no se pudo hacer, porque el estudio 2 venía de otra computadora.
  - Con d_vis = 56 m: t90 de 336 ± 17 s y J/d de 1,70 ± 0,11, contra 343 ± 19 s y 1,66 ± 0,09 en el estudio 1 con A = 1000 N. No son idénticos aunque los dos ven la puerta desde el principio. **Inferencia** (de Franco, 06/12): d_vis = 56 m y la visibilidad total dan radios de vecindad distintos, con eso cambia el orden en que se suman las fuerzas, y la dinámica amplifica el redondeo. La diferencia pareada, −7 ± 13 s (misma semilla, intervalo del 95 %), no es significativa.

## Punto extra (del TP5): radios iguales (04/12)

Pedido de Parisi (01/12, aclarado el 02/12; ver [consigna.md](consigna.md)): repetir el punto c del TP5 con el híbrido tal cual quedó y todos los radios iguales al centro del rango del TP5, comparando solo el tiempo de reloj con el del TP5, en una figura con 6 curvas.

### Diseño

- Sistema del punto c del TP5:
  - N = 60, sala de 50 m, puerta de 0,8 m;
  - A = 0 y visibilidad total, segundo target "alejarse", dt = 2 ms;
  - semillas 501 a 520;
  - TSDMD, EDMD puro y el híbrido con recuperación por el SFM (la variante principal del TP5), con T* ∈ {0,002; 0,005; 0,01; 0,02; 0,05; 0,1; 0,2; 0,5; 1} s.
- Dos casos de radios:
  - **dispersos:** uniformes en [0,18; 0,25] m, como en el TP5;
  - **iguales:** todos de 0,215 m y, por la masa proporcional al área, todos de 80 kg.
- **Los dos casos se corren en la misma tanda**, intercalados, en esta computadora (Intel Core i7-1165G7) y de a 4 corridas, como el punto c del TP5. Así las 6 curvas comparten las condiciones de la máquina. Con los datos archivados del TP5 no sería así: desde entonces cambiaron el núcleo del sistema y el motor.
- **Motor:** el del TP final con A = 0. Da las mismas salidas y los mismos cambios de modo que el del TP5 en los tres esquemas y en los dos casos de radios (semilla 503, 04/12).
- Medida principal, la del TP5: el tiempo de reloj de las corridas que terminan. Barras: desvío entre realizaciones. EDMD aparece como referencia en la figura, como pidió la corrección del TP5.
- `scripts/run_extra.py`, `scripts/resumen_extra.py` y `scripts/figura_extra.py` (`make extra`); resúmenes en `experiments/results/extra-tiempos.csv` y `extra-tiempos-pareado.csv`; figura en `figuras/extra-tiempos.pdf`.

### Resultados (04/12)

440 corridas, en el commit d440934, con la máquina sin otras tareas (carga media ~1,5 antes de empezar).

| Esquema | Trabadas, dispersos | Reloj (ms), dispersos | Trabadas, iguales | Reloj (ms), iguales |
|---|---|---|---|---|
| TSDMD | 4/20 | 109 ± 21 | 6/20 | 123 ± 36 |
| EDMD | 3/20 | 190 ± 74 | 8/20 | 177 ± 63 |
| Híbrido, T* de 0,002 a 0,5 s | 0–4/20 | 79–85 | 4–7/20 | 74–95 |
| Híbrido, T* = 1 s | 4/20 | 105 ± 26 | 6/20 | 99 ± 26 |

Con la misma semilla, el reloj sobre el de TSDMD, en las semillas en que terminan las dos corridas:

| Esquema | Dispersos | Iguales |
|---|---|---|
| EDMD | 1,70 ± 0,65 (15 semillas) | 1,41 ± 0,53 (9) |
| Híbrido, T* de 0,002 a 0,5 s | 0,73–0,80 | 0,62–0,83 |
| Híbrido, T* = 1 s | 0,99 ± 0,25 | 0,91 ± 0,31 |

- **Los radios iguales no cambian el tiempo de reloj:** todas las diferencias entre los dos casos quedan dentro de las barras.
- **El orden se mantiene en los dos casos:** el híbrido es el más barato (de 17 a 38 % menos que TSDMD con la misma semilla, salvo con T* = 1 s), y EDMD puro el más caro (1,4 a 1,7 veces TSDMD).
- **La tanda nueva con los radios del TP5 reproduce la física del TP5.** Coincide en cada configuración la cantidad de corridas trabadas, y también el t_evac (85 y 80 s para TSDMD y EDMD, contra 84,7 y 80,3 s en el TP5). El reloj sale entre 10 y 14 % más alto que el archivado (TSDMD 109 contra 98 ms; EDMD 190 contra 176 ms; híbrido con T* = 0,005 s, 79 contra 69 ms). No es el motor: con las mismas corridas (TSDMD, híbrido con T* = 0,005 s y EDMD, semillas 502 y 506, mínimo de 5 repeticiones), el del TP final tarda entre 4 % menos y 8 % más que el del TP5, sin un signo fijo. **Inferencia:** es el estado de la máquina (el sistema se actualizó desde el TP5 y había otras aplicaciones abiertas). Por eso la comparación se hace con la tanda nueva.
- **Con radios iguales se traban más corridas:** 67 de 220 contra 21 de 220, y más en 10 de las 11 configuraciones (empate con T* = 0,002 s). Las configuraciones comparten semillas, así que no son independientes; con EDMD solo, 8 contra 3 de 20 no es significativo (prueba exacta de Fisher, p = 0,16). Parisi pidió solo los tiempos, así que se informa como contexto: deja menos corridas que terminan para promediar el reloj. **Hipótesis, sin verificar:** con discos iguales, los arcos frente a la puerta son más regulares y aguantan más.

