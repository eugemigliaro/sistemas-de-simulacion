# Guion de la presentación

Lo que dice cada integrante en cada diapositiva. Las diapositivas no llevan el texto
hablado: lo que está escrito acá es lo que se cuenta, no lo que se muestra [GPRES 1.6].

Reparto y tiempos: **pendiente**. Total: 10 a 15 min [GPRES 1.3].

---

## Estudio 1 — fuerza social

### Diapositiva 15: población en el tiempo

La diapositiva solo define t90. El caudal se cuenta oralmente, porque su definición
matemática ya está en la diapositiva de observables [GPRES 2.3] y repetirla duplica.

> El otro observable, que vamos a ver en la próxima diapositiva, es el **caudal**: es el que
> nos permite elegir el *A*, comparándolo con los valores experimentales. En este gráfico el
> caudal es la pendiente de cada curva.
>
> La curva es una escalera: cada escalón es una persona que sale. Para medir el caudal no
> ajustamos nada — tomamos la salida número 50, que es el 10 % de los 500, y la salida
> número 451, que es el 90 %. Entre esas dos salieron 401 personas. El caudal es 401
> dividido el tiempo que pasó entre una y otra: es la pendiente de la recta que une esos dos
> puntos de la curva.

Ejemplo, una realización: con A = 0, la salida 50 es a los 103,9 s y la 451 a los 948,0 s,
así que J = 401/844,1 = 0,48 personas/s. Con A = 2000 N, 25,4 s y 199,5 s: J = 2,30
personas/s. Divididos por d = 0,8 m dan J/d = 0,59 y 2,88 p/(m·s).

**Por qué la secante y no un ajuste** (los tres argumentos, en orden de fuerza):

1. No medimos una pendiente instantánea sino el **ritmo promedio** del tramo, y el promedio
   es exactamente ese cociente, se ondule como se ondule en el medio.
2. Las ondulaciones son discretización, no física: cada escalón es *una* persona, y al
   promediar sobre 401 salidas las fluctuaciones individuales se lavan.
3. Usar la secante **evita un ajuste arbitrario**. Un ajuste por cuadrados mínimos
   dependería de dónde se corta y de cómo se pesa cada punto; la secante usa solo dos datos
   reales de la simulación, y es la misma regla para todos los A, así que la comparación
   entre valores de A es limpia. [GPRES 2.4.6 prohíbe interpolar con funciones arbitrarias.]

**Preguntas previstas**

- *¿Por qué 10 % y 90 %?* Las dos puntas se apartan de la recta por motivos distintos: al
  principio todavía caminan hacia la salida y nadie llegó; al final ya no hay cola y cada uno
  sale apenas llega. En el medio hay cola siempre, el ritmo lo fija la salida, y es recta.
- *¿Cómo promedian J?* Se calcula J en **cada corrida por separado**, sobre su propia curva,
  y después se promedia sobre las 10 realizaciones. No se promedian las curvas para medir
  después la pendiente de la curva promedio. Y se promedia solo sobre las corridas que llegan
  al 90 %; las trabadas se informan aparte.
- *Con A = 0, ¿sobre cuántas corridas es el promedio?* Sobre 3: las otras 7 se trabaron.
  Decirlo sin que lo pregunten.

### Diapositiva 16: calibración de A

> Esta es la diapositiva de la calibración.
>
> En el eje horizontal está *A*, la intensidad de la fuerza social, de 0 a 2000 N. Arriba el
> caudal específico, abajo el tiempo de evacuación. Cada punto es el promedio sobre las 10
> realizaciones y la barra es el desvío.
>
> Lo primero que hay que notar es que **el caudal crece con *A* en todo el rango que
> medimos**, de 0,57 a 2,86, y crece de forma casi lineal, sin saturarse. Así que acá no
> estamos optimizando: estamos **calibrando**.
>
> ¿Calibrar contra qué? *A* es un parámetro que no se puede medir en personas reales — no hay
> forma de ir a una estación y medir cuántos newtons de repulsión tiene la gente. Lo que sí
> está medido es el caudal específico. **Esa es la banda verde: de 1,25 a 2,0 personas por
> metro y por segundo**, que es lo que se observa en condiciones normales, en subtes,
> estadios y experimentos de cuello de botella.
>
> Entonces damos vuelta el problema: en vez de medir *A*, elegimos el *A* con el que el
> modelo cae adentro de esa banda.
>
> **Caen dos valores: 750 N, con 1,36, y 1000 N, con 1,67.** Entre esos dos elegimos
> **1000 N**, porque es el más cercano al centro de la banda. El criterio es nuestro, y la
> razón es tener margen: si después el caudal se mueve — y en la próxima diapositiva vamos a
> ver que se mueve — queremos estar lo más lejos posible de los dos bordes.
>
> **Este A = 1000 N es el que usamos en los estudios 2 y 3.** O sea que esta diapositiva es
> la base de todo lo que viene.
>
> Abajo, el tiempo de evacuación cuenta la misma historia desde el otro lado: **baja de 973 a
> 199 segundos**, casi un factor 5.
>
> Y hay un efecto que no está escrito en la diapositiva pero que vale la pena contar:
> **con *A* chico la salida se traba, y la fuerza social la destraba.** Con A = 0 se trabaron
> 7 de 10 corridas; con 100 y 250 N, 3 y 4; con 500 N, 1; y desde 750 N, ninguna hasta
> 1500 N. El mecanismo es el que vimos en la animación: la fuerza social separa a los agentes
> **antes** de que se toquen, y sin contacto no hay fricción. Y sin fricción el arco no se
> sostiene. Es decir: el mismo parámetro que nos sirve para ajustar el caudal es el que
> elimina los atascos.

**Preguntas previstas**

- *¿De dónde sale el rango de 1,25 a 2,0?* De la tabla de la Teórica 6 (pp. 22-23), que
  recopila nueve fuentes: normas (1,33), observaciones en subtes, estadios y seguridad contra
  incendios (1,25 a 1,92) y experimentos en cuellos de botella (1,77 a 1,97).
- *¿Por qué el centro de la banda?* Es un criterio **del grupo**, no está en las fuentes. La
  justificación es el margen. Si lo discuten, 750 N también era defendible.
- *El rango es para condiciones normales, ¿sus agentes lo son?* **No del todo, y conviene
  reconocerlo.** [B26] da, citando su referencia 13, las rapideces deseadas observadas al
  salir de una habitación: ≈0,6 m/s relajado, ≈1 m/s normal y ≲1,5 m/s nervioso. Nuestro
  v_d = 1,5 m/s, heredado del TP5, es el techo del rango nervioso. O sea que comparamos
  contra un rango de condiciones normales con agentes que caminan como nerviosos.
- *¿Entonces no hay un A óptimo?* Sí lo hay, pero **fuera del rango barrido**, y no es lo que
  buscamos. Ver abajo.
- *Con A = 2000 N hay una corrida trabada, ¿por qué?* Es el arco sin contacto del apéndice.
  No afecta a J/d ni a t90, que se miden antes.
- *Los promedios de A ≤ 500, ¿sobre cuántas corridas son?* 3, 7, 7 y 9. Decirlo antes de que
  lo pregunten: las barras de error de esos puntos se leen igual que las demás y no lo son.

**Los atascos ya no están en la diapositiva** (06/12, para descargarla): van solo acá, en lo
que se dice. La tabla completa, por si la piden: 7, 3, 4, 1, 0, 0, 0 y 1 de cada 10, para
A = 0, 100, 250, 500, 750, 1000, 1500 y 2000 N. La única con A = 2000 N es el arco sin
contacto del apéndice.

**La cita de la banda va al pie de la diapositiva** [GPRES 1.11], no en el texto del costado.

---

## El óptimo de A está fuera del rango barrido (06/12)

El caudal **no** crece con A indefinidamente. Corridas exploratorias con las mismas 10
semillas, N = 500 y visibilidad total (`experiments/raw/exploracion-a`, sin versionar):

| A (N) | Trabadas | J/d (p/(m·s)) | t90 (s) |
|---|---|---|---|
| 2000 | 1/10 | 2,86 ± 0,07 | 199 ± 5 |
| 3000 | 0/10 | 3,43 ± 0,08 | 168 ± 4 |
| 5000 | **8/10** | 3,11 ± 0,08 | 184 ± 4 |

- **J/d tiene un máximo cerca de A = 3000 N** y después baja; t90 tiene su mínimo ahí y
  después sube. El óptimo existe, pero cae **muy por encima de la banda experimental**
  (3,43 contra 2,0), así que no cambia la calibración: no queremos el A que más caudal da,
  queremos el que reproduce el caudal medido.
- **Con A = 5000 N, 8 de 10 corridas terminan con exactamente 2 agentes trabados**, después
  de que salieron los otros 498. Es el mismo mecanismo del arco sin contacto documentado con
  A = 2000 N, ahora en el 80 % de las corridas.
- **Mecanismo (inferencia, no verificado con cuadros):** la separación a la que la fuerza
  social sola equilibra a la de deseo es g\* = B ln(A τ/(m v_d)), o sea que crece como ln A:
  0,13 m con A = 1000 N, 0,19 m con 2000 N, 0,22 m con 3000 N y 0,26 m con 5000 N. Cuando esa
  separación se vuelve comparable al ancho de la puerta (0,8 m para agentes de 0,43 m de
  diámetro), dos agentes que llegan juntos ya no pasan y se sostienen mutuamente contra los
  marcos. Sin contacto no hay fricción que disipe, y sin ruido el equilibrio es permanente.
- **Por eso la diapositiva 16 no afirma que no haya un óptimo**, solo que en el rango medido
  el caudal crece. Si lo preguntan, esta es la respuesta.
