# Guion de la presentación del TP final

Las diapositivas llevan poco texto a propósito: un título, una figura o un esquema y pocas líneas. Lo que sigue es lo que se dice, y no hace falta leer en voz alta lo que ya está escrito en la diapositiva. Las animaciones corren embebidas en el PPTX. Cada integrante tiene que poder presentar cualquier parte y responder sobre todo el trabajo. Nadie agrega nada a lo que acaba de decir otro [GPRES 3.1 y 3.2].

Duración: la defensa es de 20 min (dato del grupo, 07/12; GPRES 1.3 da 10 a 15 min para los TP). Los tiempos de abajo suman unos 14 min sin el apéndice: el margen es para las preguntas, o para explicar más despacio. Son estimados: falta cronometrarlos en el ensayo.

| Parte | Integrante (propuesta, a confirmar) | Diapositivas | Tiempo |
|---|---|---|---|
| Introducción, implementación y simulaciones | Franco | 1 a 12 | 4:30 |
| Estudios 1 y 2 | Francisco | 13 a 22 | 5:20 |
| Estudio 3, punto extra y conclusiones | Eugenio | 23 a 30 | 4:20 |
| Apéndice (solo si preguntan) | quien corresponda | 31 a 33 | — |

Los números de las diapositivas de resultados salen de `valores.tex`. Los que se dicen acá y no están en la diapositiva salen de `docs/decisiones.md` (tanda final, 07/12).

---

## Introducción, implementación y simulaciones

### 1. Portada (0:15)

Buenas tardes. Somos Eugenio Migliaro, Francisco Costa y Franco Branda, del grupo 07. Vamos a presentar el trabajo final: evacuación de una sala con el Social Force Model, cuando no todos saben dónde está la salida.

### 3. Evacuar un recinto por una salida angosta (0:30)

Una sala con una sola salida angosta. Frente a la salida se forma una cola, y el ritmo al que sale la gente lo fija esa salida. Pero en una evacuación real no todos saben dónde está: unos la buscan y, mientras tanto, siguen a los que tienen cerca. La pregunta que atraviesa el trabajo es cuál de las dos cosas limita la evacuación: pasar por la salida o encontrarla.

### 4. Social Force Model (0:45)

Cada agente es un disco con masa. Tres fuerzas:
- **Deseo:** lleva la velocidad hacia la deseada, de módulo v_d y dirección e_i, en un tiempo τ.
- **Social:** repulsión entre agentes, que actúa antes de tocarse y decae exponencialmente con el hueco entre bordes. A es su intensidad y B su alcance.
- **Contacto y fricción:** solo si se superponen. Un resorte normal de constante k y una fricción tangencial κ proporcional a la superposición.

Con las paredes se usa la misma fuerza, tomando la pared como un agente de radio cero. Es la forma de [B26, p. 2], que da el mismo tratamiento a las paredes.

Lo nuevo respecto del TP5 es todo lo que decide e_i, la dirección hacia la que quiere ir. Eso es la diapositiva que sigue.

**Si preguntan:** g(x) es la superposición, o cero si no se tocan. Δv^t es la velocidad relativa tangencial.

### 5. Dirección deseada: manada, paredes y salida (1:00)

Se explica mientras corre la animación; el número de la esquina dice qué regla se está mostrando. Las flechas grises son velocidades; la azul, la dirección deseada e_i, la que deciden las reglas (los mismos colores que en la fórmula). Cuando una regla cambia e_i, la azul gira de golpe, pero el agente no: su velocidad se relaja hacia v_d e_i en un tiempo τ = 0,5 s, como dice la ecuación del modelo, y la gris alcanza a la azul de a poco.

1. **Manada.** El agente no ve la salida. Mira a los que tiene a menos de d_vis, él incluido, y toma el promedio de las direcciones en que caminan. Promediamos versores, así que cada uno pesa lo mismo, camine rápido o esté casi quieto. Después le suma un giro al azar, uniforme entre −ηπ y ηπ: η es el ruido, el pánico. Es el modelo de Vicsek del TP2, con las velocidades reales de los vecinos. Se revisa cada Δt_d = 0,5 s.
2. **Paredes.** Si ve una pared, no camina hacia ella: toma la dirección más cercana que no tenga componente hacia ninguna pared que ve. Con una pared es deslizar en paralelo; en una esquina, la única permitida se aleja de las dos.
3. **Salida.** Cuando la salida queda a menos de d_vis, va hacia ella y ya no la olvida, aunque deje de verla.

**Si preguntan por qué Vicsek y no la regla del paper:** la regla de Helbing con memoria de la dirección propia es un Vicsek sin ruido; el consenso no se deshace y la manada queda trabada en una esquina para cualquier p. Lo probamos con pilotos y Parisi aprobó el cambio el 03/12 (`docs/decisiones.md`).

### 7. Motor de simulación (0:40)

El motor está en C++20. Arranca con posiciones y radios al azar. En cada paso:
1. Actualiza la dirección deseada: primero quién ve la salida, después la manada y por último las paredes.
2. Calcula las fuerzas, con celdas: la social se corta a 1 m, más allá es despreciable.
3. Integra con Beeman predictor-corrector, con paso Δt. Hace falta el predictor-corrector porque la fuerza depende de la velocidad, por el deseo y la fricción.
4. Saca a los que cruzaron la puerta y escribe el estado.

Repite hasta que salen todos, se traba o llega a t_max. El motor solo escribe el estado del sistema; todos los observables se calculan después, en Python. El motor conserva EDMD y el híbrido del TP5, que usamos en el punto extra.

**Si preguntan por qué no EDMD:** con fuerza social no hay vuelo libre (la fuerza actúa a distancia), y con la manada la dirección deseada cambia todo el tiempo.

### 9. Sistema simulado (0:30)

La sala del TP5: 50 m de lado y una salida de 0,8 m. 500 agentes con radios al azar entre 0,18 y 0,25 m y masa proporcional al área. Los parámetros de la tabla quedan fijos; los que varían son A, N, η y d_vis, uno por estudio.

**Si preguntan por Δt:** sale de un test de convergencia (apéndice). Con 2 ms, las diferencias contra pasos más finos quedan dentro del intervalo del 95 %.

### 10. Observables: población y caudal (0:40)

n(t) son los agentes que todavía están adentro. De ahí salen dos escalares:
- **t90:** cuándo sale el 90 %. No usamos el último porque al final pueden quedar agentes trabados que no cambian nada del resto.
- **Caudal específico J/d:** la pendiente de n(t) entre el 10 % y el 90 % de las salidas, dividida por el ancho de la salida. Es la secante entre dos salidas reales, sin ajuste: el ritmo medio del tramo en que hay cola. Las puntas quedan afuera porque al principio todavía nadie llegó y al final ya no hay cola.

Cada escalar sale de una realización y después se promedia sobre las 10. Las que no llegan al 90 % de las salidas no entran, y se cuentan aparte.

### 11. Observables: búsqueda y manada (0:40)

- **s(t):** la fracción que todavía no vio la salida. El tiempo de búsqueda t_b es cuando queda el 10 % buscando, la misma regla del 90 % que t90.
- **Polarización local φ:** para cada agente que busca, el módulo del promedio de las direcciones de los que también buscan y están a menos de d_vis. Vale 1 si todos caminan igual y tiende a 0 si caminan al azar. El escalar es su media en el estacionario: desde los 20 s hasta que vio la salida la mitad.
- **Espera:** para cada agente, el tiempo entre que ve la salida y sale; se promedia sobre los agentes.

### 12. Estudios realizados (0:30)

Cada estudio varía un solo parámetro, como pidió la cátedra.
- **Estudio 1:** A, con todos viendo la salida desde el principio, para calibrarla contra el caudal experimental. Después, con ese A, N de 100 a 1000.
- **Estudio 2:** el ruido η de la manada, con d_vis = 7 m.
- **Estudio 3:** d_vis, con η = 0 y con el η que mejor evacuó en el estudio 2.

En todos hay 10 realizaciones por punto, con las mismas condiciones iniciales en todos los puntos de un barrido.

---

## Estudios 1 y 2

### 14. Estudio 1: fuerza social, animación (0:40)

Misma condición inicial y tres valores de A: los dos extremos del barrido y, en el medio, 1000 N, el que se usa desde el estudio 2. El color es la rapidez. Con A = 0, como en el TP5, los agentes solo interactúan al tocarse: frente a la salida se arman arcos con contacto y fricción que la frenan varios segundos (violeta: quietos); a los 600 s siguen adentro 212. Con 1000 N se repelen antes de tocarse y la cola fluye: el 90 % sale a los 333 s. Con 2000 N, a los 199 s.

### 15. Estudio 1: población en el tiempo (0:30)

Las 10 realizaciones de cada A. Con A = 2000 N, todas bajan juntas y rápido. Con A = 0, la pendiente es mucho menor, y en 6 de las 10 la curva se queda plana: la salida se trabó. De cada curva salen t90 y J/d, como definimos antes.

**Decirlo sin que lo pregunten:** con A = 0 los promedios son sobre las 5 realizaciones que llegaron al 90 % de las salidas; con 100 y 250 N, sobre 8 y 9. Las barras de esos puntos no se leen igual que las demás.

### 16. Estudio 1: caudal y t90 en función de A (0:50)

Arriba, el caudal específico; abajo, t90. **El caudal crece casi linealmente con A** en todo el rango, de 0,61 a 2,82 p/(m·s), y t90 baja de 928 a 202 s. Acá no se optimiza: **se calibra**. A no se puede medir en personas; el caudal específico sí. La banda verde es el rango experimental en condiciones normales, de 1,25 a 2 p/(m·s).

Caen en la banda A = 750 N (1,36) y A = 1000 N (1,66). Elegimos **1000 N**, el más cercano al centro, para tener margen si el caudal se mueve. Ese A es el que usan los estudios 2 y 3.

**Preguntas previstas:**
- *¿De dónde sale el rango?* De la tabla de la Teórica 6 (pp. 22-23), que recopila nueve fuentes: normas, observaciones en subtes, estadios y seguridad contra incendios, y experimentos de cuello de botella (1958 a 2007).
- *¿Por qué el centro de la banda?* Es un criterio del grupo, por el margen. 750 N también era defendible.
- *¿Hay un A que haga máximo el caudal?* Sí, fuera de este rango: está en el apéndice.
- *¿Sus agentes están en condiciones normales?* No del todo: v_d = 1,5 m/s, heredado del TP5, es el techo de lo que [B26] cita como nervioso.
- *¿Por qué A chico se traba?* Sin fuerza social, los agentes se tocan y la fricción sostiene el arco. La fuerza social los separa antes del contacto (inferencia nuestra, consistente con que desde 500 N no se traba ninguna).

### 17. Estudio 1: caudal en función de N (0:40)

Ahora **ponemos a prueba la calibración**: dejamos A = 1000 N y la misma sala, y movemos solo la cantidad de gente, de 100 a 1000. Si el caudal específico fuera una propiedad de la salida, esta curva sería plana. **No lo es:** baja un 38 %, de 2,32 a 1,44 p/(m·s). Con 100 y 200 agentes queda por encima del rango experimental, y con 300 en su borde. Es lo que nos había anticipado Parisi.

**Preguntas previstas:**
- *¿Por qué baja?* No es que falte cola: entre el 10 % y el 90 % de las salidas siempre hay al menos 9 agentes a menos de 2 m del centro de la salida, incluso con N = 100. Lo que cambia es el contacto: con 100 agentes se toca el 5 % de la cola; con 1000, el 96 %, y la rapidez mediana frente a la salida cae de 0,24 a 0,05 m/s. Inferencia nuestra, no probada: con más gente empujando desde atrás, la presión vence a la repulsión, aparece la fricción y la cola se frena. Está en `docs/decisiones.md`; no va en la diapositiva porque es una correlación.
- *¿Por qué de 100 a 1000?* Lo pidió Parisi en la devolución de la propuesta.
- *¿Entonces ningún A reproduce un caudal constante?* Es lo que anticipó Parisi; nosotros lo medimos solo con A = 1000 N.
- *¿Afecta a los estudios 2 y 3?* No: usan siempre N = 500, donde se calibró.

### 18. Estudio 2: ruido de la manada, animación (0:40)

Ahora no todos ven la salida: d_vis = 7 m. Azul, los que la buscan; naranja, los que ya la vieron. Con η = 0, la manada se ordena y recorre la sala en bloque, por el borde, hasta que alguno ve la salida. Con η = 1, cada uno gira al azar y la salida se encuentra de a uno: en 600 s salen 84. En el medio, η = 0,4, el que pasa al estudio 3: la manada sigue junta pero más abierta, y a la salida llega gente más repartida en el tiempo. En esta realización el 90 % sale a los 281 s, contra 326 s con η = 0.

### 19. Estudio 2: búsqueda y polarización en el tiempo (0:50)

Los tres η de las animaciones, con los mismos valores. Izquierda: la fracción que todavía no vio la salida. Con η = 0, la búsqueda termina en un par de minutos; con η = 1, en miles de segundos; con η = 0,4, en violeta, tarda un poco más que con η = 0 (t_b de 189 ± 54 s contra 135 ± 33 s). La línea punteada es el 0,1: ahí se lee t_b.

Derecha: la polarización de los que buscan. Cada curva termina cuando la mitad de los agentes ya vio la salida: después quedan pocos buscando, cada uno con pocos vecinos, y φ sube solo porque pocas direcciones al azar se cancelan menos; ya no describe a la manada. Con η = 0 se ordenan en unos 20 s, la línea vertical, y quedan cerca de 1; con η = 0,4, la manada sigue ordenada pero menos, cerca de 0,83; con η = 1 queda cerca de 0,16. El escalar del gráfico siguiente, φ̄, es la media de cada curva entre esa línea y su final.

### 20. Estudio 2: t_b y t90 en función de η (0:40)

En violeta, la búsqueda; en naranja, t90. **Hasta η = 0,5**, el 90 % ve la salida antes de que se vacíe la cola, y t90 queda en unos 310 a 335 s: lo fija la salida. **Desde η = 0,55**, la búsqueda es más lenta que la salida y t90 la sigue a pocos segundos. De ahí crece rápido, hasta unos 9400 s con η = 1. La escala de tiempo es logarítmica, porque cubre dos órdenes de magnitud.

**Si preguntan:** con η = 1, 3 de las 10 realizaciones no llegaron al 90 % de las salidas en 10 000 s.

### 21. Estudio 2: polarización en función de η (0:30)

La polarización media en el estacionario. Es la transición del Vicsek del TP2: cerca de 0,95 hasta η = 0,2, empieza a bajar y cae rápido entre 0,5 y 0,8. Con η = 1 queda en 0,16 y no en 0: cada uno ve pocos vecinos, y el promedio de pocas direcciones al azar no se anula.

### 22. Estudio 2: diferencia de t90 en función de η (0:40)

La diferencia de t90 contra la misma condición inicial con todos viendo la salida, con el intervalo del 95 %. Por debajo de 0, evacúa más rápido. Con η de 0,05 a 0,45 la diferencia es significativa en 8 de los 11 valores. **La mayor es con η = 0,4: 34 s menos.** Ese η pasa al estudio 3.

¿Por qué? Frente a la salida hay la misma cantidad de gente, pero se toca menos: el 76 % de la cola con η = 0,4 contra el 87 % si todos ven la salida. Inferencia nuestra: si la gente llega escalonada, empuja menos desde atrás. Es el mismo mecanismo que, creemos, hace bajar el caudal con N en el estudio 1.

---

## Estudio 3, punto extra y conclusiones

### 23. Estudio 3: distancia de visibilidad, animación (0:40)

η = 0 y tres valores de d_vis. Con 1 m casi nadie ve la salida: la encuentran al pasar justo al lado, y en 600 s salen 165. Con 56 m todos la ven desde el principio (la esquina más lejana está a 55,7 m): es el caso del estudio 1 con A = 1000 N, una sola cola grande. En el medio, 5 m: la manada recorre la sala y, cada vez que pasa frente a la salida, una parte la ve; la cola se llena de a tandas y queda chica. En esta realización el 90 % sale a los 266 s, antes que con 56 m (326 s).

### 24. Estudio 3: población y búsqueda en el tiempo (0:40)

En cada panel, la fracción adentro (negro) y la que todavía no vio la salida (azul punteado), promediadas sobre las 10 realizaciones. Lo sombreado entre las dos son los que ya vieron la salida y siguen adentro: la cola. Con 1 m las dos curvas van juntas: cada uno sale apenas encuentra la salida, y limita la búsqueda. Con 56 m nadie busca, todo es cola, y limita la salida. En el medio, con 5 m, la franja es angosta: la salida se encuentra de a tandas, cada vez que la manada pasa frente a ella, y en la cola nunca hay más de unos 200 agentes, contra los 500 de 56 m. Cada uno espera en promedio unos 55 s desde que ve la salida, contra 198 s cuando todos la ven. Es el caso con más caudal, como vamos a ver.

### 25. Estudio 3: t_b y t90 en función de d_vis (0:50)

Un panel por η. Azul, la búsqueda; naranja, t90; la línea, el t90 cuando todos ven la salida, que es lo que necesita la salida. **El cruce** es donde la búsqueda iguala ese tiempo: con η = 0, cerca de 3 m; con η = 0,4, entre 5 y 7 m. **Con ruido hace falta ver más lejos** para que la salida pase a limitar. Desde 10 m, t90 no se distingue del de todos viendo la salida.

Fíjense que cerca del cruce t90 queda un poco por debajo de la línea: con η = 0,4 y 7 m, 27 ± 18 s menos, significativo. Es lo mismo que vimos en el estudio 2.

**Si preguntan por qué con d_vis = 1 m y η = 0 se tarda el doble que con η = 0,4:** sin ruido, los que no encuentran la salida recorren órbitas casi cuadradas, un poco inclinadas respecto de las paredes, y pasan frente a la salida a 2 o 3 m. La inercia los mete hasta 0,75 m adentro de d_vis, la pared los empuja hacia afuera con la fuerza social y, sin ruido, la inclinación se conserva. Con ruido, tarde o temprano pasan cerca. Está en `docs/decisiones.md`.

**Si preguntan si se trabó alguna:** una de las 220 (d_vis = 14 m, η = 0): un arco con contacto en la salida, sin relación con d_vis. No entra en los promedios.

### 26. Estudio 3: caudal y espera en función de d_vis (0:40)

Arriba, el caudal específico; abajo, la espera desde que cada uno ve la salida. Mientras limita la búsqueda, el caudal no mide la salida sino a qué ritmo llega la gente: con 1 m es 0,09 p/(m·s), y la espera es de 3 s, porque nadie hace cola. A medida que crece d_vis, la espera sube hasta 198 s, cuando todos ven la salida. **El caudal es máximo cerca del cruce**, 2,1 p/(m·s) con 5 m y η = 0, contra 1,70 cuando todos ven la salida: la gente llega a la salida a medida que puede pasar.

### 27. Punto extra (TP5): tiempo de ejecución con radios iguales (0:40)

El punto c del TP5, con su sistema: 60 agentes sin fuerza social. Comparamos el tiempo de reloj de los tres esquemas con los radios del TP5 (línea llena, puntos llenos) y con todos los radios iguales a 0,215 m, el centro de ese rango (línea punteada, rombos). Las dos tandas se corrieron juntas en una sola computadora. **Los radios iguales no cambian el tiempo de reloj:** las diferencias quedan dentro de las barras. Y el orden se mantiene: el híbrido, abajo, es el más barato, entre un 17 y un 38 % menos que TSDMD con la misma condición inicial; EDMD, arriba, el más caro, de 1,4 a 1,7 veces TSDMD.

**Si preguntan:** con radios iguales se trabaron más corridas (67 de 220 contra 21 de 220), así que hay menos corridas que terminan para promediar el reloj.

### 29. Conclusiones (0:40)

Leer los cinco puntos, sin agregar nada que no se haya mostrado [GPRES 2.5].

### 30. Muchas gracias

---

## Apéndice

### 32. Apéndice: barrido extendido de A

El barrido del estudio 1 extendido hasta 10 000 N, con las mismas 10 condiciones iniciales. El caudal sube hasta una meseta y después baja. El máximo es con A = 3250 N, con J/d = 3,44 ± 0,08 p/(m·s); de 2750 a 4000 N no se distingue de él con la diferencia pareada. Está un 72 % por encima del techo del rango experimental, así que no cambia la calibración: buscamos el A que reproduce el caudal medido, no el que más caudal da.

**Por qué baja:** desde 3000 N hay corridas que terminan con exactamente 2 agentes adentro, y desde 5000 N, todas. Lo verificamos en una corrida con 5000 N: los dos quedan quietos, uno contra cada marco de la salida, sin tocarse. Cada uno está a la distancia a la que la fuerza social del marco iguala a la de deseo, B ln(Aτ/(m v_d)) ≈ 0,26 m, y la repulsión del otro no lo deja correrse al centro. Eso pasa al final, así que no cambia J/d ni t90; lo que baja el caudal es que, con tanta repulsión, la cola se separa más.

Lo último es una inferencia: no lo medimos.

### 33. Apéndice: paso temporal y corte de la fuerza social

Δt de 0,5 a 2 ms y el corte de la fuerza social en 1 y 2 m, con A = 2000 N, el mayor del estudio 1. Todas las diferencias pareadas contra el valor más fino quedan dentro del intervalo del 95 %, así que usamos Δt = 2 ms y el corte en 1 m.
