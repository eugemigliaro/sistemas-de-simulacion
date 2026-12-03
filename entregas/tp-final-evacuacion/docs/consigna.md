# Consigna del TP final

No hay un enunciado publicado. La consigna es la propuesta que el grupo le mandó a la cátedra, más la devolución de Daniel Parisi. Se conservan los textos tal como llegaron, sin direcciones de correo.

## Propuesta del grupo (segunda versión, después del primer pedido de Parisi de ordenarla en ejes)

> **1) Modelo**
>
> - Usaríamos el SFM completo de Helbing, Farkas y Vicsek (2000): fuerza de deseo, fuerza social (A = 2000 N, B = 0,08 m) y contacto con fricción, también con las paredes. Los demás parámetros quedan como en el TP5.
> - Los agentes que ven la puerta van hacia ella, como en el TP5.
> - Los que no la ven usan la regla de manada del mismo paper (ecuación 4). Su dirección deseada es (1 − p) por su dirección propia más p por el promedio de las direcciones de sus vecinos a menos de 5 m, normalizada. Es una variante del promedio de Vicsek del TP2: p pesa la dirección propia frente a la de los vecinos, y se promedia la dirección deseada, no la velocidad. La dirección propia arranca al azar y se refleja en las paredes, como en el paper.
> - Visibilidad: un agente ve la puerta cuando está a menos de una distancia d_vis, y a partir de ahí la recuerda. No tenemos en cuenta que otros agentes le tapen la vista.
> - Agentes informados: una parte de los agentes conoce la salida desde el principio y va directo a ella, sin seguir a nadie.
> - Sistema: la misma sala del TP5 (50 m × 50 m, puerta de 0,8 m), con 500 agentes como en su consigna. Con esa densidad cada agente tiene en promedio unos 16 vecinos a menos de 5 m, suficiente para que la manada tenga efecto. Así los resultados se pueden comparar directamente con los del TP5 y, si hace falta, podemos correr casos nuevos con ese motor.
>
> **2) Esquema numérico**
>
> Proponemos usar TSDMD (Beeman, el motor del TP5) en todos los estudios, volviendo a validar el dt con la fuerza social. No seguiríamos con el híbrido como eje del trabajo, por tres motivos:
> - La fuerza social actúa a cualquier distancia. Sin cortarla no hay vuelo libre, que es lo que aprovecha el EDMD.
> - Con la manada, la dirección deseada de cada agente cambia todo el tiempo según la de sus vecinos, así que tampoco hay trayectorias fijas entre eventos.
> - En el TP5, con 500 agentes, el vuelo libre era el 3 % del tiempo-agente y el ahorro del híbrido no se distinguía del ruido. Solo ahorró bastante con la sala muy diluida (27 % con 60 agentes).
>
> **3) Inputs y observables**
>
> En todos los estudios mediríamos en el tiempo: la curva de descarga (agentes adentro en función del tiempo); la polarización del TP2 de los agentes que todavía no ven la puerta; la fracción de agentes que ya vio la puerta.
>
> - Estudio 1. Fuerza social (con visibilidad total). Input: A = 0, 250, 500, 1000 y 2000 N. A = 0 es el sistema de la consigna del TP5, del que ya tenemos corridas. Observables: probabilidad de atasco, tiempo de evacuación y caudal específico (salidas por segundo y por metro de puerta, en el tramo estacionario de la curva de descarga). El caudal lo comparamos con el rango experimental de 1,25 a 2 p/(m·s) de la teórica.
> - Estudio 2. Manada (d_vis = 7 m). Input: p de 0 a 1, de a 0,1. Observables: tiempo hasta que sale el 90 % de los agentes, agentes evacuados a un tiempo fijo y polarización media durante la búsqueda. Pregunta: si hay un p óptimo con una sola puerta, como el p = 0,4 que encuentra el paper con dos.
> - Estudio 3. Visibilidad (con p = 0 y con el p óptimo del estudio 2). Input: d_vis = 1, 2, 4, 7, 10, 20, 35 y 56 m. Con 56 m la puerta se ve desde toda la sala. Observables: para cada agente, cuánto tarda en ver la puerta (búsqueda) y cuánto tarda desde que la ve hasta que sale (cola y paso). Graficamos los dos promedios contra d_vis: donde se cruzan cambia lo que limita la evacuación. Control: si el caudal en la puerta llega al máximo del estudio 1, la puerta está saturada y lo que limita es atravesarla.
> - Estudio 4. Agentes informados (d_vis = 7 m y el p óptimo del estudio 2). Input: cantidad de informados de 0 a 500 (0, 5, 10, 25, 50, 100, 250 y 500). Observables: probabilidad de que salgan todos antes de un tiempo máximo fijo, y tiempo de evacuación. Pregunta: cuál es la fracción mínima de informados con la que salen todos en casi todas las corridas.
>
> **4) Fecha**
>
> Pensamos rendir en la primera fecha de diciembre, el 11/12. No sabemos bien cómo usted quiere que sea el formato de la entrega, pero si es necesario podemos presentar otro día o entregar la presentación y el código asincrónicamente.

## Devolución de Parisi (recibida el 01/12/2026)

> Por favor al escribir a la catedra copiar a todos los miembros del grupo.
>
> OK con el tema propuesto. Peeeeero .... :
>
> - Presentacion: Hagan las diapositivas pensando que quieren mostrar y contar como si fueran a dar una clase y se lo explican a gente que es la primera vez en el tema. Ademas recuerden hacer una presentacion clara y bien organizada y seguir el formato indicado en las guias de formato
>
> - Observables. Lo estandar para los observables es que tengan su evolucion temporal y si observable escalar asociado que se desprende de la evolucion temporal. Ejemplos: Poblacion vs tiempo --> Tiempo de evacuacion; Polarizacion --> Polarizacion media en el estacionario; ...al menos el primero deberia estar en todos los estudios.
>
>   En su propuesta estan un poco mezclados y hay observables que no se entiende como se van a medir, como probabilidades de atasco,.. o por que a veces tiempo a 90% y otras a 100% de agentes evacuados, etc. Simplificar y unificar. Y definir bien, por ejemplo dependiendo de la definicion de proba de atasco , podria no tener una evolucion temporal previa asociada, pero casos como este son excepcion y no regla.
>
> - Estudios:
>   .) Estudio 1 (entiendo que B queda fijo, perfecto), para el A hallados para N=500 tq el caudal especifico se parece al experimental, variar tambien el N de agentes de 100 hasta 1000. Y veran por que la fuerza social no es amigable al tratar de reproducir el caudal específico experimental que para condiciones normales deberia ser constante.
>   .) 4 Estudios parecen demasiados. Si los pueden ordernar de forma que quede claro que variable independiente está en juego en cada estudio, hagan los 4. Pero si es medio complicado mejor elijan 3 estudios (2 de los ultios 3) eso puede ayudar a ordenar los resultados.
>   .) Dado que son 3 les pido un punto extra: Retomar el modelo hibrido tal cual está, pero usar todas todas las particulas con el mismo radio. y estudiar solamente los tiempos que duran las simulaciones en los 3 casos. Solo esa unica figura de resultados, y compararla con la obtenida en el TP5. Podrian estar las 6 curvas en la misma figura o en dos figuras, dependiendo la mano del artista que haga la figura.
>
> FINALMENTE: Como el 11 y el 18 tomaré final escrito. Tenemos que coordinar un horario distinto para Uds. Podria ser a las 14 hs?, igual lo confirmamos mas cerca de la fecha
>
> IMPORTANTE: No olviden que la entrega de TP final debe incluir un INFORME.
>
> RECUERDO que Uds. deben tener TODO el entendimento y conocimiento de lo que estan mostrando.

## Segunda respuesta de Parisi (registrada el 02/12/2026)

Respuesta a la consulta del grupo sobre el punto extra y los observables:

> Hola como están
>
> OK con t90 y/o t100 pueden usar mismo para todos o uno u otro segun la necesidad, solo que no estaba aclarado en la propuesta, pero en los resultados puede ser que tenga sentido usar uno u otro dependiendo el caso.
>
> El punto extra no tiene relacion con esta propuesta. Seria algo extra del TP5. Los 3 casos son TSD o ED o híbrido. Solo comparar el tiempo de wall clock de las simulaciones. cuando los radios no tienen dispersión (son todos iguales al medio del usado en el TP5).
>
> Saludos

## Tercera respuesta de Parisi (registrada el 03/12/2026)

Respuesta al mail del grupo con el modelo de manada nuevo (Vicsek con velocidades y paredes):

> Ok con los cambios.
> Pueden hacer los cambios del modelo que crean necesarios para que el estudio tenga sentido.
> Lo importante que los estudios se presenten de forma ordenada, variando de a 1 parametro a la vez, etc.
>
> Cuando habla de que promediar las velocidades pesan menos los que estan quietos, deberian promediar los versores de esas velocidades (todos pesan uno).
> Pero si lo solucionaron de otra manera, ok.
>
> Creo que no me constestaron aun si pueden a las 14 hs?
>
> Saludos

## Qué quedó acordado

Según la respuesta del grupo, preparada el 01/12. El texto exacto que se mandó no está en el repositorio.

- **Fecha:** 11/12/2026 a las 14 h. Al 03/12 Parisi seguía esperando que el grupo confirmara el horario. Entrega: presentación, informe [GINF] y código.
- **Tres estudios**, cada uno con una sola variable independiente:
  1. **Fuerza social**, con visibilidad total: barrido de A con N = 500; con el A cuyo caudal específico se parece al experimental, barrido de N de 100 a 1000.
  2. **Manada**: barrido de p de 0 a 1, con d_vis = 7 m.
  3. **Visibilidad**: barrido de d_vis de 1 a 56 m, con p = 0 y con el p óptimo del estudio 2.
- El estudio de agentes informados queda afuera.
- **Observables unificados:**
  - En todos: población en función del tiempo → t90 (instante en que salió el 90 %). En el estudio 1, además, el caudal específico: pendiente del tramo recto de la población dividida por el ancho de la puerta.
  - Estudio 2: polarización de los que todavía no ven la puerta → su media en el estacionario.
  - Estudio 3: agentes que todavía no vieron la puerta → tiempo de búsqueda (cuando la vio el 90 %), para compararlo con t90.
  - Corridas trabadas: 300 s sin salidas mientras queda adentro alguien que ya vio la puerta. Se informan aparte.
  - t90 y t100: Parisi acepta usar uno u otro según el caso (02/12), siempre que quede aclarado cuál se usa.
- **Punto extra** (confirmado el 02/12): es del TP5, no de este trabajo. Se repite el estudio de tiempos de ejecución del TP5 (punto c), con TSDMD, EDMD e híbrido, con todos los radios iguales al centro del rango del TP5: (0,18 + 0,25)/2 = 0,215 m. Solo se compara el tiempo de reloj de las simulaciones, en una figura junto con la del TP5 (6 curvas).
- **Modelo de manada:** Parisi aprobó el 03/12 reemplazar la regla de Helbing por un Vicsek con velocidades y paredes (ver decisiones.md), con libertad para cambiar el modelo si el estudio lo necesita. Pide que los estudios varíen un parámetro a la vez. Sugiere promediar los versores de las velocidades (todos pesan uno) en lugar de sumar las velocidades, pero acepta otra solución. El grupo adoptó los versores el 03/12, después de un piloto sin trampa (ver decisiones.md).
- **Barridos de los estudios 2 y 3:** con el modelo nuevo, el estudio 2 barre η en lugar de p, y el estudio 3 usa η = 0 y un η elegido en el estudio 2 (ver decisiones.md).
