"""
arbol_final.py -- Imprime el árbol de los DOS ÚLTIMOS TURNOS de una partida real,
con los valores minimax de cada nodo. Sirve para comprobar el cálculo a mano que
pide el informe (entregable 2).

Juega una partida (semilla fija) hasta antes del turno 5 y desde ahí imprime:
    turno 5 (persona, nodo MIN) -> azar -> turno 6 (PNJ, nodo MAX) -> azar -> final

Uso:
    python arbol_final.py --variante base --semilla 3 --persona minimax
    python arbol_final.py --variante A --semilla 11 --persona azar > arbol.txt
"""

import argparse
import random

from agentes import AgenteAzar, AgenteMinimax, AgenteVoraz
from juego import NOMBRES_ZONA, PERSONA, PNJ, Juego
from minimax import Minimax


def resumen(e) -> str:
    """Estado en una línea."""
    peces = ",".join(f"{NOMBRES_ZONA[z][:3]}={e.peces[z]}" for z in range(1, 5))
    return (f"pos(P={NOMBRES_ZONA[e.pos[PERSONA]]}, PNJ={NOMBRES_ZONA[e.pos[PNJ]]}) "
            f"pts(P={e.puntos[PERSONA]}, PNJ={e.puntos[PNJ]}) peces[{peces}] "
            f"red(P={e.red[PERSONA]},PNJ={e.red[PNJ]}) carn(P={e.carnada[PERSONA]},PNJ={e.carnada[PNJ]})")


def imprimir(juego: Juego, motor: Minimax, e, sangria=0):
    """Imprime recursivamente un nodo de decisión (MIN/MAX) y sus acciones/azar."""
    pad = "    " * sangria
    tipo = "MAX (PNJ)" if juego.jugador(e) == PNJ else "MIN (persona)"
    v, _ = motor.valor(e)
    print(f"{pad}[{tipo}] turno {e.turno + 1}  valor = {v:+.4f}")
    print(f"{pad}  estado: {resumen(e)}")
    for a in juego.acciones(e):
        va, _ = motor._valor_accion(e, a)
        print(f"{pad}  - {juego.describir(e, a)}   [AZAR] valor = {va:+.4f}")
        finales = {}                                   # resultado final -> probabilidad
        for p, s in juego.resultados(e, a):
            if juego.es_terminal(s):
                u = juego.utilidad(s)
                clave = (u, s.puntos[PERSONA], s.puntos[PNJ])
                finales[clave] = finales.get(clave, 0.0) + p
            else:
                print(f"{pad}      p = {p:.4f}  ->")
                imprimir(juego, motor, s, sangria + 3)
        for (u, pp, pn), p in sorted(finales.items()):
            txt = {1: "gana PNJ", 0: "empate", -1: "gana persona"}[u]
            print(f"{pad}      p = {p:.4f}  -> FIN {pp}-{pn} ({txt}, valor {u:+d})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variante", choices=["base", "A", "B"], default="base")
    ap.add_argument("--semilla", type=int, default=1)
    ap.add_argument("--persona", choices=["minimax", "voraz", "azar"], default="minimax",
                    help="cómo juega la persona simulada en los primeros 4 turnos")
    args = ap.parse_args()

    juego = Juego(args.variante)
    motor = Minimax(juego)
    rng = random.Random(args.semilla)
    agentes = {"minimax": AgenteMinimax(juego, motor), "voraz": AgenteVoraz(juego),
               "azar": AgenteAzar(juego)}
    persona = agentes[args.persona]
    pnj = AgenteMinimax(juego, motor)

    # Juega los primeros 4 turnos (índices 0..3) de una partida real.
    e = juego.estado_inicial()
    while e.turno < 4:
        ag = persona if juego.jugador(e) == PERSONA else pnj
        a = ag.elegir(e, rng)
        print(f"Turno {e.turno + 1} ({'persona' if juego.jugador(e) == PERSONA else 'PNJ'}): "
              f"{juego.describir(e, a)}")
        e, texto = juego.tirar(e, a, rng, texto=True)
        print(f"    {texto}")

    print("\n" + "=" * 70)
    print("ÁRBOL DE LOS DOS ÚLTIMOS TURNOS (valores desde el punto de vista del PNJ)")
    print("=" * 70)
    imprimir(juego, motor, e)


if __name__ == "__main__":
    main()
