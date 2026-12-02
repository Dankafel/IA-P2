"""
agentes.py -- Políticas (formas de decidir) que pueden jugar cualquiera de los dos lados.

Todas tienen el método elegir(estado, rng) -> Accion:

    AgenteMinimax : decide con minimax (el PNJ maximiza, la persona minimiza).
    AgenteVoraz   : elige la acción con más puntos esperados EN ESE TURNO.
    AgenteAzar    : elige al azar entre las acciones legales.
"""

from juego import Juego
from minimax import EPS, Minimax


class AgenteMinimax:
    """
    Usa minimax hasta el final de la partida. Se puede compartir el motor (y su
    memoria) entre varias partidas: el valor de un estado nunca cambia, así que
    reutilizarlo acelera los experimentos sin alterar ninguna decisión.
    """
    nombre = "minimax"

    def __init__(self, juego: Juego, motor: Minimax = None):
        self.juego = juego
        self.motor = motor if motor is not None else Minimax(juego)
        self._decisiones = {}          # clave de estado -> acción ya decidida

    def elegir(self, e, rng=None):
        clave = self.juego.clave(e)
        if clave not in self._decisiones:
            self._decisiones[clave], _ = self.motor.elegir(e)
        return self._decisiones[clave]


class AgenteVoraz:
    """
    Maximiza los puntos propios esperados en el turno (miopía total: no mira el
    futuro ni al rival). En la variante B el castigo de la tormenta cuenta como
    puntos perdidos. Los empates se rompen al azar (con el rng de la partida).
    """
    nombre = "voraz"

    def __init__(self, juego: Juego):
        self.juego = juego

    def elegir(self, e, rng):
        jug = self.juego.jugador(e)
        mejores, mejor_valor = [], None
        for accion in self.juego.acciones(e):
            # Esperanza de (puntos propios después - puntos propios antes).
            esperados = sum(p * (s.puntos[jug] - e.puntos[jug])
                            for p, s in self.juego.resultados(e, accion))
            if mejor_valor is None or esperados > mejor_valor + EPS:
                mejor_valor, mejores = esperados, [accion]
            elif abs(esperados - mejor_valor) <= EPS:
                mejores.append(accion)
        return rng.choice(mejores)


class AgenteAzar:
    """Elige con probabilidad uniforme entre las acciones legales."""
    nombre = "azar"

    def __init__(self, juego: Juego):
        self.juego = juego

    def elegir(self, e, rng):
        return rng.choice(self.juego.acciones(e))
