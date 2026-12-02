# Resultados de los experimentos

Semilla = 2026. Valores desde el punto de vista del PNJ (+1 gana el PNJ, 0 empate, -1 gana la persona). La persona mueve primero.


## Juego base

### Experimento 1: valor del estado inicial

- Valor del estado inicial: **-0.118056**
- Nodos del árbol completo: 708,967 (estados de decisión distintos calculados con memoria: 7,221; tiempo 0.23 s)
- Mejor primera acción de la persona: **Ir a Bahía y pescar con anzuelo** (valor -0.118056)
- Ventaja: la persona (quien mueve primero)

| Primera acción de la persona | Valor (visto por el PNJ) |
|---|---:|
| Ir a Bahía y pescar con anzuelo | -0.118056 |
| Ir a Bahía y pescar con red | +0.007909 |
| Ir a Manglar y pescar con anzuelo | +0.042052 |
| Ir a Manglar y pescar con red | +0.237269 |
| Quedarse en Puerto (sin pesca) | +0.590856 |

### Experimento 2: minimax vs minimax (10,000 partidas)

| Gana PNJ | Empates | Gana persona | Promedio | IC 95% | Valor teórico | ¿Dentro del IC? |
|---:|---:|---:|---:|---|---:|:-:|
| 4289 | 105 | 5606 | -0.1317 | [-0.1510, -0.1124] | -0.1181 | sí |

### Experimento 3: PNJ vs persona simulada (1,000 partidas por combinación)

| PNJ | Persona simulada | Victorias PNJ | Empates | Derrotas PNJ | Promedio |
|---|---|---:|---:|---:|---:|
| minimax | azar | 737 | 51 | 212 | +0.525 |
| minimax | voraz | 538 | 31 | 431 | +0.107 |
| voraz | azar | 669 | 92 | 239 | +0.430 |
| voraz | voraz | 390 | 58 | 552 | -0.162 |
| azar | azar | 399 | 154 | 447 | -0.048 |
| azar | voraz | 195 | 79 | 726 | -0.531 |

## Variante A (carnada)

### Experimento 1: valor del estado inicial

- Valor del estado inicial: **-0.105903**
- Nodos del árbol completo: 4,717,156 (estados de decisión distintos calculados con memoria: 25,591; tiempo 1.10 s)
- Mejor primera acción de la persona: **Ir a Bahía y pescar con anzuelo** (valor -0.105903)
- Ventaja: la persona (quien mueve primero)

| Primera acción de la persona | Valor (visto por el PNJ) |
|---|---:|
| Ir a Bahía y pescar con anzuelo | -0.105903 |
| Ir a Bahía y pescar con anzuelo + carnada | -0.080054 |
| Ir a Bahía y pescar con red | +0.021991 |
| Ir a Manglar y pescar con anzuelo | +0.055684 |
| Ir a Manglar y pescar con anzuelo + carnada | +0.105324 |
| Ir a Manglar y pescar con red | +0.247878 |
| Quedarse en Puerto (sin pesca) | +0.666667 |

### Experimento 2: minimax vs minimax (10,000 partidas)

| Gana PNJ | Empates | Gana persona | Promedio | IC 95% | Valor teórico | ¿Dentro del IC? |
|---:|---:|---:|---:|---|---:|:-:|
| 4426 | 205 | 5369 | -0.0943 | [-0.1136, -0.0750] | -0.1059 | sí |

### Experimento 3: PNJ vs persona simulada (1,000 partidas por combinación)

| PNJ | Persona simulada | Victorias PNJ | Empates | Derrotas PNJ | Promedio |
|---|---|---:|---:|---:|---:|
| minimax | azar | 748 | 43 | 209 | +0.539 |
| minimax | voraz | 487 | 13 | 500 | -0.013 |
| voraz | azar | 639 | 76 | 285 | +0.354 |
| voraz | voraz | 284 | 75 | 641 | -0.357 |
| azar | azar | 415 | 130 | 455 | -0.040 |
| azar | voraz | 182 | 104 | 714 | -0.532 |

## Variante B (mal tiempo)

### Experimento 1: valor del estado inicial

- Valor del estado inicial: **-0.090404**
- Nodos del árbol completo: 1,878,537 (estados de decisión distintos calculados con memoria: 16,074; tiempo 0.57 s)
- Mejor primera acción de la persona: **Ir a Bahía y pescar con anzuelo** (valor -0.090404)
- Ventaja: la persona (quien mueve primero)

| Primera acción de la persona | Valor (visto por el PNJ) |
|---|---:|
| Ir a Bahía y pescar con anzuelo | -0.090404 |
| Ir a Bahía y pescar con red | +0.022319 |
| Ir a Manglar y pescar con anzuelo | +0.108555 |
| Ir a Manglar y pescar con red | +0.283999 |
| Quedarse en Puerto (sin pesca) | +0.463867 |

### Experimento 2: minimax vs minimax (10,000 partidas)

| Gana PNJ | Empates | Gana persona | Promedio | IC 95% | Valor teórico | ¿Dentro del IC? |
|---:|---:|---:|---:|---|---:|:-:|
| 4183 | 657 | 5160 | -0.0977 | [-0.1165, -0.0789] | -0.0904 | sí |

### Experimento 3: PNJ vs persona simulada (1,000 partidas por combinación)

| PNJ | Persona simulada | Victorias PNJ | Empates | Derrotas PNJ | Promedio |
|---|---|---:|---:|---:|---:|
| minimax | azar | 727 | 72 | 201 | +0.526 |
| minimax | voraz | 492 | 80 | 428 | +0.064 |
| voraz | azar | 638 | 111 | 251 | +0.387 |
| voraz | voraz | 416 | 93 | 491 | -0.075 |
| azar | azar | 441 | 146 | 413 | +0.028 |
| azar | voraz | 198 | 106 | 696 | -0.498 |

## Experimento 4: comparación entre juegos

| Juego | Valor inicial | Mejor primera acción de la persona | Nodos del árbol |
|---|---:|---|---:|
| Juego base | -0.1181 | Ir a Bahía y pescar con anzuelo | 708,967 |
| Variante A (carnada) | -0.1059 | Ir a Bahía y pescar con anzuelo | 4,717,156 |
| Variante B (mal tiempo) | -0.0904 | Ir a Bahía y pescar con anzuelo | 1,878,537 |

### Cómo juega el PNJ (minimax vs minimax): zona de destino por turno del PNJ

Porcentaje de partidas en que el PNJ va a cada zona en su turno 1, 2 y 3.

| Juego | Turno PNJ | Puerto | Manglar | Bahía | Arrecife | Mar abierto |
|---|---:|---:|---:|---:|---:|---:|
| Juego base | 1 | 0.0% | 0.0% | 100.0% | 0.0% | 0.0% |
| Juego base | 2 | 0.0% | 0.0% | 8.1% | 91.9% | 0.0% |
| Juego base | 3 | 0.0% | 7.0% | 7.3% | 64.3% | 21.4% |
| Variante A (carnada) | 1 | 0.0% | 66.7% | 33.3% | 0.0% | 0.0% |
| Variante A (carnada) | 2 | 0.0% | 0.0% | 8.0% | 92.0% | 0.0% |
| Variante A (carnada) | 3 | 0.0% | 4.8% | 7.5% | 69.0% | 18.7% |
| Variante B (mal tiempo) | 1 | 0.0% | 0.0% | 100.0% | 0.0% | 0.0% |
| Variante B (mal tiempo) | 2 | 0.0% | 0.0% | 62.2% | 37.8% | 0.0% |
| Variante B (mal tiempo) | 3 | 0.0% | 6.8% | 31.6% | 50.0% | 11.6% |

### Pesca del PNJ en Arrecife y Mar abierto (promedio por partida)

| Juego | Acciones con pesca | Pesca en Arrecife o Mar abierto | Pesca en Mar abierto |
|---|---:|---:|---:|
| Juego base | 3.000 | 1.776 | 0.214 |
| Variante A (carnada) | 3.000 | 1.797 | 0.187 |
| Variante B (mal tiempo) | 3.000 | 0.994 | 0.116 |

### Variante A: uso de la carnada (minimax vs minimax)

**PNJ**: usa la carnada en 80.8% de las partidas.

| Su turno | Manglar | Bahía | Arrecife | Mar abierto |
|---:|---:|---:|---:|---:|
| 1 | 0.0% | 0.0% | 0.0% | 0.0% |
| 2 | 0.0% | 0.0% | 62.7% | 0.0% |
| 3 | 1.9% | 5.6% | 10.6% | 0.0% |

**Persona**: usa la carnada en 100.0% de las partidas.

| Su turno | Manglar | Bahía | Arrecife | Mar abierto |
|---:|---:|---:|---:|---:|
| 1 | 0.0% | 0.0% | 0.0% | 0.0% |
| 2 | 0.0% | 0.0% | 72.9% | 0.0% |
| 3 | 0.0% | 8.4% | 10.0% | 8.7% |

(Porcentaje de partidas en que la carnada se gasta en ese turno y zona.)
