"""
simulacion.py -- Juega partidas completas entre dos agentes (sin interfaz).
Lo usan los experimentos. Separa el "cómo se juega" de las reglas y de la IA.
"""

from juego import PERSONA, PNJ, Juego


def jugar_partida(juego: Juego, agente_persona, agente_pnj, rng):
    """
    Juega una partida completa.
    Devuelve (resultado, historial, estado_final) donde:
      resultado : +1 gana el PNJ, 0 empate, -1 gana la persona
      historial : lista de (turno, jugador, accion) en orden
    """
    agentes = (agente_persona, agente_pnj)       # indexados por PERSONA / PNJ
    e = juego.estado_inicial()
    historial = []
    while not juego.es_terminal(e):
        jug = juego.jugador(e)
        accion = agentes[jug].elegir(e, rng)
        historial.append((e.turno, jug, accion))
        e, _ = juego.tirar(e, accion, rng)        # lanza los dados de verdad
    return juego.utilidad(e), historial, e
