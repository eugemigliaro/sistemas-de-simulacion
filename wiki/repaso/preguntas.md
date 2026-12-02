# Preguntas de repaso

## Sistemas y modelos

1. ¿Qué decisiones separan al sistema real, el modelo físico-matemático, el modelo computacional y la simulación?
2. ¿Por qué un modelo es una aproximación no única?
3. ¿Qué información debe contener el estado para determinar la salida futura?
4. ¿Cómo se distinguen modelos estáticos y dinámicos, lineales y no lineales, deterministas y estocásticos?
5. ¿Qué diferencia una simulación de tiempo discreto de una basada en eventos?
6. ¿Por qué una animación no es equivalente a una simulación?

## Estadística y resultados

7. ¿Cómo cambian las normalizaciones de un histograma, una distribución discreta y una densidad de probabilidad?
8. ¿Por qué una simulación estocástica debe repetirse con semillas distintas?
9. ¿Qué información debe acompañar una barra de error?
10. ¿Cómo se eligen las cifras significativas de un promedio y su error?
11. ¿Qué función de error usa la teórica para ajustar un parámetro y qué significa minimizarla?
12. ¿Por qué la cátedra rechaza interpolaciones arbitrarias sin modelo teórico?

## Muchas partículas y materia activa

13. ¿Por qué las interacciones de corto alcance permiten evitar el cálculo de todos los pares?
14. ¿Qué distingue a la materia activa de otros sistemas fuera del equilibrio?
15. ¿Cómo pueden interacciones locales simples producir comportamiento emergente?
16. ¿Qué tres reglas forman el modelo de bandadas de Reynolds?
17. ¿Cómo surgen *freezing by heating* y *faster is slower* en modelos de peatones?

## Cell Index Method y TP1

18. ¿Cómo se asigna una partícula a una celda y qué celdas deben revisarse en dos dimensiones?
19. ¿Qué relación debe haber entre $L/M$ y el alcance de interacción si solo se revisan celdas adyacentes?
20. ¿Cómo se aprovecha la simetría $d_{ij}=d_{ji}$ sin omitir pares?
21. ¿Qué cambia en los bordes cuando se usan condiciones periódicas?
22. ¿Qué almacenan los arreglos `HEAD` y `LIST`?
23. ¿Por qué el mejor valor de $M$ no es necesariamente el máximo posible?
24. ¿Qué experimentos pide el TP1 para separar el efecto de $N$ del efecto de la densidad?
25. ¿Qué datos mínimos deben contener los archivos estático, dinámico y de salida?

## Comunicación

26. ¿Por qué informe y presentación deben ser autocontenidos aunque describan el mismo trabajo?
27. ¿Qué diferencia hay entre el tratamiento de figuras y referencias en un informe y en una presentación?
28. ¿Qué secuencia propone la guía para convertir evolución temporal en resultados paramétricos?
29. ¿Qué condiciones debe cumplir una afirmación para aparecer como conclusión?
30. ¿Cómo se prepara una exposición grupal para evitar partes desbalanceadas o respuestas superpuestas?

## Autómatas celulares y fluidos en retícula

31. ¿Qué propiedades definen un autómata celular y qué papel cumplen $k$ y $r$?
32. ¿Cómo se distinguen las vecindades de von Neumann y Moore?
33. ¿Cuáles son las reglas del Juego de la Vida y por qué ilustran emergencia?
34. ¿Qué caracteriza las cuatro clases cualitativas de Wolfram?
35. ¿Por qué el modelo FHP usa una retícula hexagonal?
36. ¿Qué ocurre en las etapas de propagación y colisión?
37. ¿Qué magnitudes deben conservar las colisiones para recuperar hidrodinámica macroscópica?
38. ¿Por qué hacen falta promedios espaciales y temporales para obtener campos macroscópicos?

## Bandadas y TP2

39. ¿Cómo actualiza posición y orientación una partícula en el modelo de Vicsek?
40. ¿Por qué el promedio angular debe calcularse con seno, coseno y `atan2`?
41. ¿Qué mide la polarización $v_a$ y cuáles son sus valores límite?
42. ¿Cuál es la diferencia exacta entre el modelo estándar y el modelo votante?
43. ¿Cómo se define el cluster más grande y el observable $S$ en el TP2?
44. ¿Cómo determinarías el comienzo del estacionario sin elegirlo arbitrariamente?
45. ¿Qué comparaciones deben mantenerse en las mismas figuras para aislar modelo, densidad y ruido?
46. ¿Por qué el simulador y la animación deben ser módulos independientes?

## Simulación dirigida por eventos y TP3

47. ¿Cuándo es válido representar una colisión como un evento instantáneo?
48. ¿Qué diferencia operativa hay entre avanzar con un $\Delta t$ fijo y avanzar hasta el próximo evento?
49. ¿Qué seis etapas forman el ciclo de una simulación de discos rígidos dirigida por eventos?
50. ¿Cómo se calcula el tiempo candidato de choque con una pared y qué casos deben descartarse?
51. ¿Qué significan $\Delta\mathbf r$, $\Delta\mathbf v$, $\sigma$ y el discriminante $d$ en la predicción de una colisión binaria?
52. ¿Por qué $\Delta\mathbf v\cdot\Delta\mathbf r\geq0$ permite descartar una colisión futura?
53. ¿Qué magnitudes deben conservarse al resolver una colisión elástica?
54. ¿Cómo puede detectarse que un evento guardado en una cola de prioridad quedó invalidado?
55. ¿Cómo se define un gol, la fracción $F_u(t)$ y el tiempo $t_{90}$ en el TP3?
56. ¿Qué restricciones geométricas debe satisfacer una configuración de obstáculos?
57. ¿Por qué $t_{90}$ debe obtenerse por realización antes de calcular su promedio y su barra de error?
58. ¿Qué referencia experimental debe acompañar siempre a las configuraciones con obstáculos?
59. ¿Cómo se estima el coeficiente de difusión a partir del DCM y qué convención dimensional debe aclararse?
60. ¿Qué archivos se entregan y qué contenido debe excluirse del ZIP de código?

## Lecciones de la devolución del TP2

61. ¿Qué debe producir el motor de simulación y qué debe quedar para el post-proceso?
62. ¿Con qué criterio se decide si un dato es un parámetro físico del sistema o solo configuración de la corrida?
63. ¿Por qué el inicio del estacionario es un resultado y no un parámetro?
64. ¿Qué falta en una diapositiva que define $v_a(t)$ y $S(t)$ pero no dice cómo se obtienen los puntos y las barras de error de las curvas?
65. ¿Por qué un cociente entre umbrales de ruido de dos modelos puede confundir más que aclarar?

## Paso temporal, TP4 y devolución del TP3

66. ¿Cuándo conviene integrar fuerzas con paso fijo en lugar de predecir choques instantáneos?
67. ¿Qué instante corresponde a la velocidad centrada de Verlet y cómo evitar desfasar la energía cinética de la potencial?
68. ¿Cómo se inicializa un método que requiere posiciones o aceleraciones anteriores?
69. ¿Por qué el amortiguamiento exige revisar las evaluaciones de aceleración en Velocity Verlet y Beeman?
70. ¿Qué pasos define exactamente la diapositiva 23 para Euler predictor-corrector?
71. ¿Qué diferencia hay entre error de un paso, error global y ECM temporal?
72. ¿Por qué debe elegirse el paso del billar con energía total, incluidos los resortes de pared?
73. ¿Cómo se construye y actualiza la partícula imagen en una pared circular?
74. ¿Por qué cambiar el color es un cambio de estado y calcular la fracción usada es post-proceso?
75. ¿Qué requisitos de duración, repeticiones y rango de N tiene el estudio de rendimiento?
76. ¿Cómo informarías una realización que no alcanza el 90 % o el 100 % antes del corte?
77. ¿Qué conjunto se promedia en un histograma de rapidez a tiempo fijo y cuál en un tiempo medio de conversión?
78. ¿Qué se ajusta en Maxwell–Boltzmann 2D y con qué referencia energética se compara?
79. ¿Por qué un mapa de calor es apropiado para (x0, N) y no la primera opción para Fu(t)?
80. ¿Qué excepción hace el TP4 a la secuencia animación, evolución temporal y observable escalar?
81. ¿Qué contenido queda fuera del ZIP y qué declaración sobre IA exige la consigna?

82. ¿Por qué calcular el cruce de 0,9 en la curva Fu promediada no equivale a promediar los t90 de cada realización?
83. ¿Qué distingue el mínimo observado en once posiciones de un óptimo exacto, y qué representan sus barras de desvío estándar?
84. ¿Por qué el paso validado durante 30 s debe volver a comprobarse antes de un estudio de 100 s?
85. ¿Qué permite discutir la comparación N=100/N=20 sobre colisiones y qué no puede afirmarse sin medir su frecuencia?
86. ¿Por qué integrar el modelo de Maxwell–Boltzmann dentro de cada bin evita confundir una densidad media con un valor puntual?
87. ¿Por qué la energía cinética estacionaria puede ser menor que la inicial aunque se conserve la energía total?
88. ¿Qué diferencia hay entre ajustar el histograma medio, promediar ajustes individuales y estimar una incertidumbre formal del ajuste?
89. ¿Por qué una ventana compatible con estacionariedad no determina necesariamente el primer instante de relajación?
90. ¿Por qué la densidad que minimiza el t90 medio puede diferir de la que minimiza t100, y qué permiten afirmar los mínimos muestrales?
91. ¿Qué diferencia hay entre la media completa de un tiempo, una cota por censura y la media restringida de min(T,tau)?
92. ¿Por qué no se deben concatenar trayectorias calculadas con distintos pasos, aunque partan del mismo estado?
93. ¿Cómo puede una partícula desplazarse apreciablemente sin alcanzar con frecuencia obstáculos próximos al centro?
94. ¿Por qué el mapa de cinco realizaciones por celda no tiene necesariamente el mismo promedio que un estudio de diez realizaciones en esa configuración?

## Medios granulares

95. ¿Qué propiedades separan a un medio granular de un sólido, un líquido o un gas?
96. ¿Qué predice la ley de Janssen para la presión en un silo y de qué parámetros depende la profundidad de saturación?
97. ¿Por qué el caudal de Beverloo no depende de la altura de la columna, y qué corrige el término $d-cr$?
98. ¿Por qué un medio granular denso se simula con contactos blandos y paso fijo en lugar de colisiones instantáneas?
99. ¿Qué diferencia hay entre las opciones tangenciales T.1, T.2 y T.3, y cuál necesita memoria del contacto?
100. ¿Cómo se proyectan $F_N$ y $F_T$ a cartesianas con $\hat{\mathbf e}_t=(-e_{ny},e_{nx})$?
101. ¿Qué fija la escala $\Delta t\approx0{,}1\sqrt{m/k_n}$ y qué pasa si el paso es demasiado grande?
102. ¿Por qué conviene guardar el estado contando pasos enteros en lugar de comparar `t/Δt2` con su redondeo?
103. ¿Qué es un esferopolígono y por qué evita la rugosidad artificial de representar formas con racimos de discos?
104. ¿Cómo se calcula la fuerza entre dos esferopolígonos a partir de pares vértice–lado, y dónde se aplica para el torque?

## Dinámica peatonal

105. ¿Qué distingue el régimen cooperativo del competitivo, y qué observables caracterizan cada uno?
106. ¿Qué es el efecto *faster is slower* y en qué sistemas además de peatones se observó?
107. ¿Qué miden el diagrama fundamental y el caudal específico, y qué rango de caudal reportan los datos experimentales?
108. ¿Qué tres fuerzas suma el Social Force Model y cuál de ellas se elimina en el TP5?
109. ¿Cómo actúa la fuerza de autopropulsión del SFM y qué papel tiene $\tau$?
110. ¿Qué campos usa el autómata celular *bionics-inspired* y cómo determinan la probabilidad de transición?
111. ¿Qué reglas sigue el CPM sin contacto y con contacto, y qué relación hay entre radio y velocidad deseada?
112. ¿Por qué en el CPM el paso temporal es parte de las reglas del modelo?
113. ¿Cómo detecta una colisión futura la elusión predictiva y hacia dónde apunta la fuerza evasiva?
114. ¿Qué dos heurísticas usa el modelo cognitivo para elegir dirección y rapidez deseadas?
115. ¿Qué diferencia hay entre modificar la dirección deseada y agregar una fuerza de elusión?
116. ¿Qué niveles (estratégico, táctico, operativo) distingue la navegación peatonal y a cuál pertenecen SFM, CPM y la elusión?
117. ¿Qué ventajas y qué requisitos tiene una simulación guiada por datos frente a un modelo de fuerzas?

## TP5

118. ¿Qué restricciones impone el TP5 a la capa de elusión del Problema 1?
119. ¿Qué penaliza la métrica a iguales tiempos que no penaliza la del punto más cercano?
120. ¿Qué diferencia hay entre calibración poblacional, individual y validación cruzada, y qué pregunta responde cada una?
121. ¿Cómo afectan al error los agentes que aparecen tarde en el evento, los cuadros faltantes y la definición de rapidez media?
122. ¿Por qué un dato experimental puede tener una distancia mínima menor que la suma de radios del modelo?
123. ¿Qué criterio de pasaje EDMD ↔ TSDMD propondrías para la evacuación, y cuál sería su parámetro principal?
124. ¿Cómo se garantiza que no se pierdan contactos ni aparezcan superposiciones al cambiar de esquema?
125. ¿Qué curvas y escalares pide el Problema 2 para comparar los tres esquemas, y qué se mide en la misma computadora?
126. ¿Qué dos variantes de escalamiento con N pide el Problema 2 y por qué separan densidad de tamaño?
127. Según la devolución del TP5, ¿qué parte de la descripción del sistema va en la Introducción y qué parte en Simulaciones? ¿Por qué el esquema híbrido es una excepción a la guía?
128. ¿Por qué un contador acumulado en el bucle del motor, como `agent_steps`, cuenta como observable calculado en el motor? ¿Cómo se obtiene la misma cifra en el post-proceso?
129. ¿Qué diferencia hay entre graficar el número de agentes en cada esquema y la fracción en cada esquema? ¿Qué muestra la fracción después de los 35 s que el conteo no muestra?
130. ¿Por qué un corte arbitrario de la simulación no debe fijar la escala del eje temporal de las curvas de población?
