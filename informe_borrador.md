# Pesca en el Pacífico: minimax con decisiones aleatorias

**Introducción a la Inteligencia Artificial, Universidad del Valle. Grupo 50.**
Integrantes: Daniel Felipe Gonzalez 2459631 - Jose Manuel Rojas 2459522. Fecha: 8 de diciembre.

> **Borrador.** Los números vienen de `resultados/resultados.md` (semilla 2026). Los textos marcados con
> _[COMPLETAR]_ requieren decisión o trabajo del equipo (variante elegida, árbol calculado a mano).
> El informe final debe tener máximo 10 páginas.

---

## 1. Juegos implementados

Se implementaron el **juego base** y **las dos variantes** (A: carnada, B: mal tiempo), todas con el mismo código de
minimax; solo cambian las reglas en `juego.py`. Los experimentos 1 a 3 se hicieron en las tres versiones y el
experimento 4 las compara entre sí. Variante elegida para el informe: **ambas**.

## 2. Representación del estado

El estado es una tupla inmutable (`Estado`) con los mismos campos en los tres juegos:

| Campo | Significado | Ejemplo inicial |
|---|---|---|
| `turno` | Turnos jugados (0 a 6). Par: juega la persona; impar: el PNJ. 6 = fin. | 0 |
| `pos` | Zona de la persona y del PNJ | (Puerto, Puerto) |
| `peces` | Peces que quedan en cada zona | (0, 3, 3, 4, 1) |
| `puntos` | Puntos de la persona y del PNJ | (0, 0) |
| `red` | 1 si la lancha aún tiene su red | (1, 1) |
| `carnada` | Carnadas que le quedan (solo variante A) | (0, 0) en base y B; (1, 1) en A |

Una **acción** es *destino + forma de pesca*: `ninguna`, `anzuelo`, `carnada` (solo A) o `red`. Si el destino es
el puerto o ya no tiene peces, la única forma es `ninguna`; si tiene peces, hay que pescar.

**Memoización.** Estados equivalentes se calculan una sola vez. En el juego base y en A solo importa la
*diferencia* de puntos (la utilidad depende solo de quién va arriba), así que se agrupan por diferencia. En B se
usan los puntos absolutos, porque la tormenta resta 1 punto con piso en 0.

## 3. Nodos de azar y probabilidades

Cada acción con dado es un nodo de azar; las probabilidades son exactas (no se simulan) y los resultados que dejan
el mismo estado se suman.

| Situación | Resultados y probabilidades |
|---|---|
| Anzuelo (d6) en Manglar / Bahía / Arrecife / Mar | captura con 5/6, 4/6, 3/6, 1/6 |
| Anzuelo con rival en la zona (estorbo) | 4/6, 3/6, 2/6, 0 |
| Anzuelo con carnada (variante A) | Manglar 1 (seguro), Bahía 5/6, Arrecife 4/6, Mar 2/6 |
| Anzuelo con carnada y estorbo | 5/6 en Manglar, 4/6 en Bahía, 3/6 en Arrecife, 1/6 en Mar |
| Red (d4 − 2) | 0 peces: 1/2; 1 pez: 1/4; 2 peces: 1/4 (limitado a los peces que quedan) |
| Red con estorbo | 0 peces: 3/4; 1 pez: 1/4 |
| Tormenta (variante B), tras pescar en Arrecife o Mar | d4 = 1: 1/4 (−1 punto, vuelve al puerto); 3/4 sin novedad |

Valor de cada tipo de nodo (desde el punto de vista del PNJ): MAX = máximo (PNJ), MIN = mínimo (persona),
AZAR = Σ P(resultado) · V(estado siguiente). Las hojas valen +1, 0 o −1.

**Verificación del ejemplo 4.1 del enunciado.** `pruebas.py` reproduce el último turno del ejemplo: el PNJ obtiene
5/6 quedándose en el Manglar, 0 yéndose al puerto y 1/2 yendo al Arrecife, y elige el Manglar.

**Desempate del PNJ** (requisito 5.1.4): entre acciones de igual valor, la que deja mayor diferencia de puntos
esperada; si persiste el empate, la primera en el orden fijo de acciones.

## 4. Árbol de los dos últimos turnos de una partida real

_[COMPLETAR: calcular a mano el árbol de una partida que ustedes jueguen y compararlo con `arbol_final.py`.]_

Ejemplos generados por el programa para comprobar su cálculo (en `resultados/`):

* `arbol_ultimos_dos_turnos_base_semilla15.txt` (juego base, valor del nodo MIN = +0.6667).
* `arbol_ultimos_dos_turnos_B_semilla31.txt` (variante B, valor = −0.4688).

Para generar el de su propia partida: `python arbol_final.py --variante base --semilla S --persona voraz`.

## 5. Experimentos

Valores desde el punto de vista del PNJ: **+1 gana el PNJ, 0 empate, −1 gana la persona**. La persona mueve primero.

### 5.1 Experimento 1: valor del estado inicial

| Juego | Valor inicial | Nodos del árbol completo | Estados de decisión distintos |
|---|---:|---:|---:|
| Base | −0.1181 | 708 967 | 7 221 |
| Variante A | −0.1059 | 4 717 156 | 25 591 |
| Variante B | −0.0904 | 1 878 537 | 16 074 |

Valor de cada primera acción de la persona (menor = mejor para la persona):

| Primera acción | Base | A | B |
|---|---:|---:|---:|
| Bahía + anzuelo | **−0.1181** | **−0.1059** | **−0.0904** |
| Bahía + anzuelo + carnada | n/a | −0.0801 | n/a |
| Bahía + red | +0.0079 | +0.0220 | +0.0223 |
| Manglar + anzuelo | +0.0421 | +0.0557 | +0.1086 |
| Manglar + anzuelo + carnada | n/a | +0.1053 | n/a |
| Manglar + red | +0.2373 | +0.2479 | +0.2840 |
| Quedarse en el puerto | +0.5909 | +0.6667 | +0.4639 |

**Qué le conviene a la persona y quién tiene ventaja.** En los tres juegos la mejor primera jugada es **ir a la
Bahía y pescar con anzuelo**, y la ventaja es de **la persona** (quien mueve primero): el valor es negativo en
todos. En el juego base, −0.118 significa que, con juego óptimo de ambos, la probabilidad de que gane la
persona supera en unos 11.8 puntos porcentuales a la del PNJ. Quedarse en el puerto es la peor primera jugada
(+0.59 a favor del PNJ): se regala el turno de pesca. Guardar la red para después es mejor que gastarla de entrada.

### 5.2 Experimento 2: minimax contra minimax (10 000 partidas)

| Juego | Gana PNJ | Empates | Gana persona | Promedio | IC 95 % | Valor teórico | ¿Dentro? |
|---|---:|---:|---:|---:|---|---:|:-:|
| Base | 4289 | 105 | 5606 | −0.1317 | [−0.1510, −0.1124] | −0.1181 | sí |
| Variante A | 4426 | 205 | 5369 | −0.0943 | [−0.1136, −0.0750] | −0.1059 | sí |
| Variante B | 4183 | 657 | 5160 | −0.0977 | [−0.1165, −0.0789] | −0.0904 | sí |

El promedio de los resultados se acerca al valor del estado inicial en los tres juegos: el valor teórico cae
dentro del intervalo de confianza del 95 % en todos. Esto es consistente con que el minimax calcula bien las
esperanzas. Con 10 000 partidas el error estándar es de unos 0.01, así que diferencias de ese orden son ruido muestral.

### 5.3 Experimento 3: tres PNJ contra personas simuladas (1 000 partidas por combinación)

Victorias / empates / derrotas **del PNJ**:

| PNJ | Persona | Base | Variante A | Variante B |
|---|---|---|---|---|
| minimax | azar | 737 / 51 / 212 | 748 / 43 / 209 | 727 / 72 / 201 |
| minimax | voraz | 538 / 31 / 431 | 487 / 13 / 500 | 492 / 80 / 428 |
| voraz | azar | 669 / 92 / 239 | 639 / 76 / 285 | 638 / 111 / 251 |
| voraz | voraz | 390 / 58 / 552 | 284 / 75 / 641 | 416 / 93 / 491 |
| azar | azar | 399 / 154 / 447 | 415 / 130 / 455 | 441 / 146 / 413 |
| azar | voraz | 195 / 79 / 726 | 182 / 104 / 714 | 198 / 106 / 696 |

**Lectura.** Contra la misma persona, el orden es siempre minimax ≥ voraz ≥ azar. Contra una persona al azar,
minimax gana alrededor del 73 al 75 % de las partidas. Contra una persona voraz, que es más difícil, el PNJ minimax
queda cerca del equilibrio (en el juego base gana 538 y pierde 431; en A queda 487 contra 500, es decir, no
supera a la persona voraz). Dos factores que conviene discutir: (a) la persona mueve primero y eso vale
ventaja; (b) minimax supone que la persona juega óptimo y busca el mejor resultado en el *peor caso*, no el mejor
resultado contra *ese* rival concreto, así que puede rendir menos de lo posible frente a un rival imperfecto.
El PNJ al azar es el peor y pierde por mucho contra la persona voraz (entre 70 y 73 % de las partidas).

### 5.4 Experimento 4: comparación entre juegos

**Valor inicial y mejor jugada.** La ventaja del primer jugador baja de 0.118 (base) a 0.106 (A) y a 0.090 (B).
La mejor primera jugada no cambia (Bahía + anzuelo). Estos valores son exactos, no muestrales.

**Zona de destino del PNJ por turno** (minimax contra minimax):

| Juego | Turno PNJ | Manglar | Bahía | Arrecife | Mar abierto |
|---|---:|---:|---:|---:|---:|
| Base | 1 | 0 % | 100 % | 0 % | 0 % |
| Base | 2 | 0 % | 8.1 % | 91.9 % | 0 % |
| Base | 3 | 7.0 % | 7.3 % | 64.3 % | 21.4 % |
| A | 1 | 66.7 % | 33.3 % | 0 % | 0 % |
| A | 2 | 0 % | 8.0 % | 92.0 % | 0 % |
| A | 3 | 4.8 % | 7.5 % | 69.0 % | 18.7 % |
| B | 1 | 0 % | 100 % | 0 % | 0 % |
| B | 2 | 0 % | 62.2 % | 37.8 % | 0 % |
| B | 3 | 6.8 % | 31.6 % | 50.0 % | 11.6 % |

**Variante A (carnada).** El PNJ gasta la carnada en el 80.8 % de las partidas (la persona, en el 100 %). El uso
se concentra en el segundo turno de cada lado y en el Arrecife (62.7 % de las partidas para el PNJ y 72.9 % para la
persona). En el tercer turno se usa más dispersa (Bahía, Arrecife, Mar abierto). _[COMPLETAR: explicación. Ojo: en
puntos esperados la carnada rendiría más en Mar abierto (de 1/6 a 2/6 con 4 puntos por pez) que en el Arrecife, así
que la preferencia por el Arrecife no se explica solo con eso; puede depender de cuánto se necesita para ganar en
ese turno. Se puede comprobar midiendo la diferencia de puntos en el momento en que se usa.]_
El primer movimiento del PNJ también cambia: pasa de ir siempre a la Bahía a ir al Manglar el 66.7 % de las veces
(esto depende además de lo que haya hecho la persona en su primer turno).

**Variante B (mal tiempo).** La tormenta cambia la forma de jugar del PNJ. Pesca en Arrecife o Mar abierto 0.99
veces por partida frente a 1.78 en el juego base (−44 %), y en Mar abierto 0.12 frente a 0.21. En su turno 2 va al
Arrecife el 37.8 % de las veces (91.9 % en base) y prefiere quedarse en la Bahía. Es decir, el riesgo de perder un
punto y volver al puerto desplaza al PNJ hacia zonas seguras. En B la ventaja del primer jugador también es menor
(0.090 frente a 0.118); esto es un dato exacto, pero la relación causal con el cambio de conducta del PNJ no está
demostrada y habría que analizarla antes de afirmarla.

## 6. Conclusiones

1. El minimax con nodos de azar resuelve el juego completo: 0.7 millones de nodos en el base, 4.7 millones en A y
   1.9 millones en B, en 0.3, 1.2 y 0.5 segundos con memoización (7 221, 25 591 y 16 074 estados de decisión distintos).
2. El juego está sesgado a favor de quien mueve primero (la persona) en las tres versiones, con ventaja de 9 a 12
   puntos porcentuales; la mejor apertura es siempre Bahía + anzuelo.
3. El promedio de 10 000 partidas minimax contra minimax coincide con el valor teórico dentro del intervalo de
   confianza, lo que valida la implementación de los nodos de azar.
4. Minimax supera al voraz y al azar, pero no es invencible contra rivales imperfectos porque asume un rival
   óptimo. Si se quisiera explotar a un rival débil habría que modelar su comportamiento en los nodos del oponente.
5. Las variantes cambian poco el valor inicial pero sí la conducta: la carnada se usa casi siempre y sobre todo en el
   Arrecife; el mal tiempo reduce a casi la mitad las visitas al Arrecife y Mar abierto.

---

## Anexo: cómo reproducir

```
python pruebas.py
python experimentos.py --semilla 2026
python main.py --variante A --semilla 42
```
