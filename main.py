"""
main.py -- INTERFAZ DE CONSOLA: partida de una persona contra el PNJ (minimax).

Ejemplos:
    python main.py                              # menú interactivo
    python main.py --variante A --semilla 42    # variante carnada, dados repetibles
    python main.py --variante B --auto          # demo: la persona juega al azar

Este archivo solo muestra información y pide datos: las reglas están en juego.py
y la IA en minimax.py.
"""

import argparse
import random
import time

from juego import (NOMBRES_ZONA, PERSONA, PNJ, PUNTOS_POR_PEZ, TURNOS_TOTALES,
                   Juego)
from minimax import Minimax

MAPA = r"""
                 [Manglar]
                /         \
     [Puerto]                [Arrecife]----[Mar abierto]
                \         /
                 [Bahía]
"""

TITULOS = {"base": "Juego base", "A": "Variante A: carnada", "B": "Variante B: mal tiempo"}


def mostrar_estado(juego: Juego, e):
    """Imprime el mapa y el estado: posiciones, peces, puntos, redes y carnadas."""
    jug = juego.jugador(e)
    print("\n" + "=" * 64)
    if juego.es_terminal(e):
        print(f"ESTADO FINAL (se jugaron los {TURNOS_TOTALES} turnos)")
    else:
        print(f"TURNO {e.turno + 1} de {TURNOS_TOTALES} -- juega: "
              f"{'la PERSONA' if jug == PERSONA else 'el PNJ'}")
    print("=" * 64)
    print(MAPA)
    print(f"{'Zona':<13}{'Pts/pez':>8}{'Peces':>7}   Lanchas")
    for z, nombre in enumerate(NOMBRES_ZONA):
        lanchas = []
        if e.pos[PERSONA] == z:
            lanchas.append("PERSONA")
        if e.pos[PNJ] == z:
            lanchas.append("PNJ")
        peces = "-" if z == 0 else str(e.peces[z])
        print(f"{nombre:<13}{PUNTOS_POR_PEZ[z]:>8}{peces:>7}   {', '.join(lanchas)}")
    extra = lambda j: (f"red: {'sí' if e.red[j] else 'usada'}"
                       + (f", carnada: {e.carnada[j]}" if juego.variante == "A" else ""))
    print(f"\nPuntos  PERSONA: {e.puntos[PERSONA]:>2}  ({extra(PERSONA)})")
    print(f"Puntos  PNJ    : {e.puntos[PNJ]:>2}  ({extra(PNJ)})")


def pedir_accion(juego: Juego, e, acciones):
    """Muestra las acciones legales numeradas y pide una a la persona."""
    print("\nTus acciones:")
    for i, a in enumerate(acciones, 1):
        print(f"  {i:>2}) {juego.describir(e, a)}")
    while True:
        try:
            s = input("Elige el número de tu acción: ").strip()
        except EOFError:
            raise SystemExit("\nEntrada terminada.")
        if s.isdigit() and 1 <= int(s) <= len(acciones):
            return acciones[int(s) - 1]
        print("Opción inválida, intenta de nuevo.")


def turno_pnj(juego: Juego, e):
    """
    El PNJ busca con minimax desde el estado actual hasta el final de la partida
    (con memoria vacía: así los nodos y el tiempo reportados son los de ESTA búsqueda).
    Muestra el valor de cada acción, la elegida, los nodos recorridos y el tiempo.
    """
    motor = Minimax(juego)
    t0 = time.perf_counter()
    elegida, evaluadas = motor.elegir(e)
    tiempo = time.perf_counter() - t0
    nodos_arbol = 1 + sum(r.nodos for r in evaluadas)

    print("\nEl PNJ analiza sus acciones (valor: +1 gana PNJ, 0 empate, -1 gana persona):")
    for r in evaluadas:
        marca = "  <-- ELEGIDA" if r.accion == elegida else ""
        print(f"  {r.valor:+.4f}  {juego.describir(e, r.accion)}{marca}")
    print(f"  Nodos del árbol recorrido: {nodos_arbol:,} "
          f"({motor.estados_expandidos:,} estados de decisión distintos calculados)")
    print(f"  Tiempo de búsqueda: {tiempo * 1000:.1f} ms")
    print("  (Desempate: a igual valor, mayor diferencia de puntos esperada; luego orden fijo.)")
    return elegida


def elegir_variante_interactivo() -> str:
    print("¿Qué juego quieres jugar?")
    print("  1) Juego base\n  2) Variante A: carnada\n  3) Variante B: mal tiempo")
    while True:
        try:
            s = input("Opción: ").strip()
        except EOFError:
            raise SystemExit("\nEntrada terminada.")
        if s in ("1", "2", "3"):
            return ("base", "A", "B")[int(s) - 1]


def main():
    ap = argparse.ArgumentParser(description="Pesca en el Pacífico: persona vs PNJ (minimax)")
    ap.add_argument("--variante", choices=["base", "A", "B"], help="juego a jugar")
    ap.add_argument("--semilla", type=int, help="semilla de los dados (partida repetible)")
    ap.add_argument("--auto", action="store_true",
                    help="demo: la persona juega al azar (sin pedir datos)")
    args = ap.parse_args()

    variante = args.variante or elegir_variante_interactivo()
    semilla = args.semilla if args.semilla is not None else random.randrange(10 ** 6)
    rng = random.Random(semilla)                 # TODOS los dados salen de este generador
    juego = Juego(variante)

    print(f"\n*** PESCA EN EL PACÍFICO -- {TITULOS[variante]} ***")
    print(f"Semilla de los dados: {semilla}  (usa --semilla {semilla} para repetir la partida)")

    e = juego.estado_inicial()
    while not juego.es_terminal(e):
        mostrar_estado(juego, e)
        acciones = juego.acciones(e)
        if juego.jugador(e) == PERSONA:
            if args.auto:
                accion = rng.choice(acciones)
                print(f"\n(auto) La persona elige: {juego.describir(e, accion)}")
            else:
                accion = pedir_accion(juego, e, acciones)
        else:
            accion = turno_pnj(juego, e)
        print(f"\n>> {'PERSONA' if juego.jugador(e) == PERSONA else 'PNJ'}: "
              f"{juego.describir(e, accion)}")
        e, texto = juego.tirar(e, accion, rng, texto=True)
        print(f"   {texto}")

    mostrar_estado(juego, e)
    print("\n" + "#" * 64)
    print(f"FIN DE LA PARTIDA  --  Persona {e.puntos[PERSONA]}  vs  PNJ {e.puntos[PNJ]}")
    u = juego.utilidad(e)
    print("Resultado:", {1: "¡Gana el PNJ!", 0: "Empate.", -1: "¡Ganaste tú!"}[u])
    print("#" * 64)


if __name__ == "__main__":
    main()
