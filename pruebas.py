"""
pruebas.py -- Pruebas automáticas de las reglas y de minimax.
Ejecutar:  python pruebas.py
"""

import random

from juego import (ARRECIFE, BAHIA, MANGLAR, MAR, PERSONA, PNJ, PUERTO,
                   Accion, Estado, Juego)
from minimax import Minimax


def casi(a, b, tol=1e-9):
    return abs(a - b) <= tol


def prueba_ejemplo_enunciado():
    """Ejemplo 4.1 del enunciado: último turno del juego base. El valor debe ser 5/6."""
    juego = Juego("base")
    e = Estado(
        turno=5,                         # último turno (juega el PNJ)
        pos=(MAR, MANGLAR),              # persona en mar abierto, PNJ en el Manglar
        peces=(0, 1, 3, 4, 1),           # en el Manglar queda 1 pez; en el Arrecife 4
        puntos=(2, 2),                   # van empatados 2 a 2
        red=(1, 0),                      # el PNJ ya usó su red
        carnada=(0, 0),
    )
    motor = Minimax(juego)
    evaluadas = {(r.accion.destino, r.accion.pesca): r.valor
                 for r in motor.evaluar_acciones(e)}
    assert len(evaluadas) == 3, evaluadas                       # quedarse, puerto, arrecife
    assert casi(evaluadas[(MANGLAR, "anzuelo")], 5 / 6)
    assert casi(evaluadas[(PUERTO, "ninguna")], 0.0)
    assert casi(evaluadas[(ARRECIFE, "anzuelo")], 0.5)
    accion, _ = motor.elegir(e)
    assert accion == Accion(MANGLAR, "anzuelo")
    print("OK  ejemplo 4.1 del enunciado (valor 5/6, el PNJ se queda en el Manglar)")


def prueba_umbrales_variante_a():
    """Tabla de la sección 3.1: número necesario en el d6 con estorbo y carnada."""
    juego = Juego("A")
    base = juego.estado_inicial()
    # (zona, hay_rival, con_carnada) -> número necesario
    esperado = {
        (MANGLAR, False, False): 2, (MANGLAR, False, True): 1,
        (MANGLAR, True, False): 3,  (MANGLAR, True, True): 2,
        (BAHIA, False, False): 3,   (BAHIA, False, True): 2,
        (BAHIA, True, False): 4,    (BAHIA, True, True): 3,
        (ARRECIFE, False, False): 4, (ARRECIFE, False, True): 3,
        (ARRECIFE, True, False): 5, (ARRECIFE, True, True): 4,
        (MAR, False, False): 6,     (MAR, False, True): 5,
        (MAR, True, False): 7,      (MAR, True, True): 6,   # 7 = imposible
    }
    for (zona, rival, carnada), nec in esperado.items():
        rival_pos = zona if rival else PUERTO
        e = base._replace(turno=0, pos=(PUERTO, rival_pos))
        a = Accion(zona, "carnada" if carnada else "anzuelo")
        assert juego._necesario(e, PERSONA, a) == nec, (zona, rival, carnada)
    print("OK  tabla de la variante A (carnada y estorbo)")


def prueba_red():
    """Red: d4-2 peces (mín. 0), el estorbo resta 1, y no excede los peces que quedan."""
    juego = Juego("base")
    e = juego.estado_inicial()
    a = Accion(ARRECIFE, "red")
    dist = {s.peces[ARRECIFE]: p for p, s in juego.resultados(e, a)}
    assert casi(dist[4], 0.5) and casi(dist[3], 0.25) and casi(dist[2], 0.25)
    # Con estorbo (rival en el arrecife): solo con d4=4 captura 1 pez.
    e2 = e._replace(pos=(PUERTO, ARRECIFE))
    dist = {s.peces[ARRECIFE]: p for p, s in juego.resultados(e2, a)}
    assert casi(dist[4], 0.75) and casi(dist[3], 0.25)
    # Mar abierto tiene 1 solo pez: con d4=3 captura 1 y con d4=4 (2 peces) solo
    # puede capturar 1. Queda 0 peces con prob. 2/4 y 1 pez con prob. 2/4.
    dist = {s.peces[MAR]: p for p, s in juego.resultados(e, Accion(MAR, "red"))}
    assert casi(dist[0], 0.5) and casi(dist[1], 0.5)
    print("OK  red (probabilidades, estorbo y límite de peces)")


def prueba_tormenta():
    """Variante B: tormenta en Arrecife/Mar abierto, suma antes de restar, piso en 0."""
    juego = Juego("B")
    e = juego.estado_inicial()
    # Pesca en el arrecife con anzuelo: éxito (1/2) o fallo (1/2), luego d4 (1/4 tormenta).
    res = juego.resultados(e, Accion(ARRECIFE, "anzuelo"))
    assert len(res) == 4 and casi(sum(p for p, _ in res), 1.0)
    for p, s in res:
        if s.pos[PERSONA] == PUERTO:                      # hubo tormenta
            assert casi(p, 0.125)
            if s.peces[ARRECIFE] == 3:                    # capturó 1 pez (3 puntos)
                assert s.puntos[PERSONA] == 2             # 3 capturados - 1 de tormenta
            else:                                         # no capturó: 0 - 1 -> piso en 0
                assert s.puntos[PERSONA] == 0
        # sin tormenta
        if s.pos[PERSONA] == ARRECIFE:
            assert s.puntos[PERSONA] in (0, 3)
    # Fallo + tormenta: los puntos no bajan de 0.
    fallos = [s for p, s in res if s.pos[PERSONA] == PUERTO and s.peces[ARRECIFE] == 4]
    assert fallos and fallos[0].puntos[PERSONA] == 0
    # Pescar en Bahía o Manglar nunca provoca tormenta.
    assert all(s.pos[PERSONA] == BAHIA for _, s in juego.resultados(e, Accion(BAHIA, "anzuelo")))
    # Moverse sin pescar tampoco: ir al puerto.
    assert juego.resultados(e, Accion(PUERTO, "ninguna"))[0][1].pos[PERSONA] == PUERTO
    print("OK  variante B (tormenta, puntos mínimos 0, solo Arrecife/Mar)")


def prueba_consistencia_azar():
    """
    En 300 partidas aleatorias: las probabilidades de cada nodo de azar suman 1 y el
    estado que produce tirar() (dados reales) siempre es uno de los resultados posibles.
    """
    rng = random.Random(7)
    for variante in ("base", "A", "B"):
        juego = Juego(variante)
        for _ in range(300):
            e = juego.estado_inicial()
            while not juego.es_terminal(e):
                acciones = juego.acciones(e)
                assert acciones, "Siempre debe haber al menos una acción legal"
                for a in acciones:
                    dist = juego.resultados(e, a)
                    assert casi(sum(p for p, _ in dist), 1.0)
                a = rng.choice(acciones)
                posibles = {s for _, s in juego.resultados(e, a)}
                siguiente, _ = juego.tirar(e, a, rng)
                assert siguiente in posibles
                e = siguiente
    print("OK  consistencia de probabilidades en las 3 variantes")


def prueba_acciones_legales():
    """Debe pescar si hay peces; en el puerto o sin peces no se pesca; red una sola vez."""
    juego = Juego("A")
    e = juego.estado_inicial()
    acc = juego.acciones(e)
    assert Accion(PUERTO, "ninguna") in acc
    assert Accion(MANGLAR, "ninguna") not in acc             # hay peces: debe pescar
    assert {a.pesca for a in acc if a.destino == MANGLAR} == {"anzuelo", "carnada", "red"}
    sin_red = e._replace(red=(0, 1), carnada=(0, 1))
    assert {a.pesca for a in juego.acciones(sin_red) if a.destino == MANGLAR} == {"anzuelo"}
    vacio = e._replace(peces=(0, 0, 3, 4, 1))
    assert Accion(MANGLAR, "ninguna") in juego.acciones(vacio)  # sin peces: turno sin pesca
    print("OK  acciones legales")


if __name__ == "__main__":
    prueba_ejemplo_enunciado()
    prueba_umbrales_variante_a()
    prueba_red()
    prueba_tormenta()
    prueba_consistencia_azar()
    prueba_acciones_legales()
    print("\nTodas las pruebas pasaron.")
