"""
experimentos.py -- Experimentos 1 a 4 del enunciado, para el juego base y las dos variantes.

    1. Valor del estado inicial y de cada primera acción de la persona.
    2. Minimax vs minimax (N partidas): el promedio debe acercarse al valor inicial.
    3. Tres PNJ (minimax, voraz, azar) vs dos personas simuladas (azar, voraz).
    4. Comparación base vs variantes (uso de la carnada, visitas al Arrecife/Mar abierto...).

Uso:
    python experimentos.py                       # 10 000 partidas en el exp. 2, 1 000 en el 3
    python experimentos.py --partidas 20000 --semilla 7
    python experimentos.py --variantes base A    # solo algunas configuraciones

Escribe resultados/resultados.json y resultados/resultados.md (tablas listas para el informe).
"""

import argparse
import json
import math
import os
import random
import time
from collections import Counter, defaultdict

from agentes import AgenteAzar, AgenteMinimax, AgenteVoraz
from juego import (ARRECIFE, MAR, NOMBRES_ZONA, PERSONA, PNJ, TURNOS_TOTALES,
                   Juego)
from minimax import Minimax
from simulacion import jugar_partida

NOMBRES_VARIANTE = {"base": "Juego base", "A": "Variante A (carnada)",
                    "B": "Variante B (mal tiempo)"}


# --------------------------------------------------------------------------- #
# Experimento 1: valor del estado inicial y de cada primera acción
# --------------------------------------------------------------------------- #

def experimento1(juego: Juego, motor: Minimax) -> dict:
    """
    La persona mueve primero (nodo MIN). El valor se mide desde el punto de vista del PNJ:
    valor > 0 => ventaja del PNJ; valor < 0 => ventaja de la persona.
    """
    e0 = juego.estado_inicial()
    t0 = time.perf_counter()
    valor0, nodos = motor.valor(e0)                       # resuelve el árbol completo
    tiempo = time.perf_counter() - t0
    acciones = [(juego.describir(e0, r.accion), r.valor) for r in motor.evaluar_acciones(e0)]
    mejor = min(acciones, key=lambda x: x[1])             # la persona minimiza
    return {
        "valor_inicial": valor0,
        "nodos_arbol_completo": nodos,
        "estados_de_decision_unicos": motor.estados_expandidos,
        "tiempo_s": tiempo,
        "acciones": acciones,
        "mejor_primera_accion": mejor[0],
        "mejor_valor": mejor[1],
    }


# --------------------------------------------------------------------------- #
# Experimento 2 (y datos para el 4): minimax contra minimax
# --------------------------------------------------------------------------- #

def experimento2(juego: Juego, motor: Minimax, n: int, semilla: int, v0: float) -> dict:
    """
    n partidas con ambos lados usando minimax (la persona elige la acción de MENOR
    valor). Los dados son reales (aleatorios con semilla). Si minimax es correcto,
    el promedio de los resultados (+1, 0, -1) converge al valor del estado inicial.
    Además se acumulan estadísticas de cómo juega cada lado (para el experimento 4).
    """
    rng = random.Random(semilla)
    ag_persona, ag_pnj = AgenteMinimax(juego, motor), AgenteMinimax(juego, motor)

    conteo = Counter()
    zona_por_turno = {PERSONA: defaultdict(Counter), PNJ: defaultdict(Counter)}
    carnada_uso = {PERSONA: Counter(), PNJ: Counter()}   # (turno, zona) -> veces
    pescas = {PERSONA: 0, PNJ: 0}                         # acciones con pesca
    visitas_arr_mar = {PERSONA: 0, PNJ: 0}                # pesca en Arrecife o Mar abierto
    pesca_en_mar = {PERSONA: 0, PNJ: 0}
    carnada_total = {PERSONA: 0, PNJ: 0}

    for _ in range(n):
        resultado, hist, _fin = jugar_partida(juego, ag_persona, ag_pnj, rng)
        conteo[resultado] += 1
        for turno, jug, a in hist:
            zona_por_turno[jug][turno // 2 + 1][a.destino] += 1   # "su turno 1, 2 o 3"
            if a.pesca != "ninguna":
                pescas[jug] += 1
                if a.destino in (ARRECIFE, MAR):
                    visitas_arr_mar[jug] += 1
                if a.destino == MAR:
                    pesca_en_mar[jug] += 1
            if a.pesca == "carnada":
                carnada_total[jug] += 1
                carnada_uso[jug][(turno // 2 + 1, a.destino)] += 1

    media = (conteo[1] - conteo[-1]) / n
    varianza = (conteo[1] * (1 - media) ** 2 + conteo[0] * media ** 2
                + conteo[-1] * (-1 - media) ** 2) / (n - 1)
    error_est = math.sqrt(varianza / n)
    return {
        "partidas": n,
        "gana_pnj": conteo[1], "empates": conteo[0], "gana_persona": conteo[-1],
        "promedio": media, "error_estandar": error_est,
        "ic95": [media - 1.96 * error_est, media + 1.96 * error_est],
        "valor_teorico": v0,
        "dentro_ic95": abs(media - v0) <= 1.96 * error_est,
        # Claves como texto (así el diccionario es idéntico en memoria y en el JSON).
        "zona_por_turno": {str(j): {str(t): {str(z): n for z, n in c.items()}
                                    for t, c in d.items()}
                           for j, d in zona_por_turno.items()},
        "carnada_uso": {str(j): {f"{t}|{z}": c for (t, z), c in cu.items()}
                        for j, cu in carnada_uso.items()},
        "carnada_total": carnada_total,
        "pescas_por_partida": {str(j): pescas[j] / n for j in pescas},
        "arrecife_mar_por_partida": {str(j): visitas_arr_mar[j] / n for j in pescas},
        "mar_por_partida": {str(j): pesca_en_mar[j] / n for j in pescas},
    }


# --------------------------------------------------------------------------- #
# Experimento 3: tres PNJ contra dos personas simuladas
# --------------------------------------------------------------------------- #

def experimento3(juego: Juego, motor: Minimax, n: int, semilla: int) -> dict:
    """
    PNJ (minimax, voraz, azar) x persona simulada (azar, voraz), n partidas por
    combinación. Se reportan victorias, empates y derrotas DEL PNJ.
    """
    fabrica = {
        "minimax": lambda: AgenteMinimax(juego, motor),
        "voraz": lambda: AgenteVoraz(juego),
        "azar": lambda: AgenteAzar(juego),
    }
    salida = {}
    k = 0
    for tipo_pnj in ("minimax", "voraz", "azar"):
        for tipo_persona in ("azar", "voraz"):
            k += 1
            rng = random.Random(semilla * 1000 + k)       # semilla distinta por combinación
            pnj, persona = fabrica[tipo_pnj](), fabrica[tipo_persona]()
            c = Counter()
            for _ in range(n):
                r, _h, _f = jugar_partida(juego, persona, pnj, rng)
                c[r] += 1
            salida[f"{tipo_pnj}|{tipo_persona}"] = {
                "victorias": c[1], "empates": c[0], "derrotas": c[-1],
                "promedio": (c[1] - c[-1]) / n,
            }
    return salida


# --------------------------------------------------------------------------- #
# Formato de resultados (Markdown)
# --------------------------------------------------------------------------- #

def a_markdown(res: dict, n2: int, n3: int, semilla: int) -> str:
    L = []
    L.append("# Resultados de los experimentos\n")
    L.append(f"Semilla = {semilla}. Valores desde el punto de vista del PNJ "
             "(+1 gana el PNJ, 0 empate, -1 gana la persona). La persona mueve primero.\n")

    for v, r in res.items():
        e1, e2, e3 = r["exp1"], r["exp2"], r["exp3"]
        L.append(f"\n## {NOMBRES_VARIANTE[v]}\n")
        L.append("### Experimento 1: valor del estado inicial\n")
        L.append(f"- Valor del estado inicial: **{e1['valor_inicial']:+.6f}**")
        L.append(f"- Nodos del árbol completo: {e1['nodos_arbol_completo']:,} "
                 f"(estados de decisión distintos calculados con memoria: "
                 f"{e1['estados_de_decision_unicos']:,}; tiempo {e1['tiempo_s']:.2f} s)")
        L.append(f"- Mejor primera acción de la persona: **{e1['mejor_primera_accion']}** "
                 f"(valor {e1['mejor_valor']:+.6f})")
        ventaja = ("el PNJ" if e1["valor_inicial"] > 1e-9 else
                   "la persona (quien mueve primero)" if e1["valor_inicial"] < -1e-9 else "nadie")
        L.append(f"- Ventaja: {ventaja}\n")
        L.append("| Primera acción de la persona | Valor (visto por el PNJ) |")
        L.append("|---|---:|")
        for desc, val in sorted(e1["acciones"], key=lambda x: x[1]):
            L.append(f"| {desc} | {val:+.6f} |")

        L.append(f"\n### Experimento 2: minimax vs minimax ({n2:,} partidas)\n")
        L.append("| Gana PNJ | Empates | Gana persona | Promedio | IC 95% | Valor teórico | ¿Dentro del IC? |")
        L.append("|---:|---:|---:|---:|---|---:|:-:|")
        L.append(f"| {e2['gana_pnj']} | {e2['empates']} | {e2['gana_persona']} | "
                 f"{e2['promedio']:+.4f} | [{e2['ic95'][0]:+.4f}, {e2['ic95'][1]:+.4f}] | "
                 f"{e2['valor_teorico']:+.4f} | {'sí' if e2['dentro_ic95'] else 'no'} |")

        L.append(f"\n### Experimento 3: PNJ vs persona simulada ({n3:,} partidas por combinación)\n")
        L.append("| PNJ | Persona simulada | Victorias PNJ | Empates | Derrotas PNJ | Promedio |")
        L.append("|---|---|---:|---:|---:|---:|")
        for clave, d in e3.items():
            pnj, per = clave.split("|")
            L.append(f"| {pnj} | {per} | {d['victorias']} | {d['empates']} | "
                     f"{d['derrotas']} | {d['promedio']:+.3f} |")

    # ---- Experimento 4: comparación ----
    L.append("\n## Experimento 4: comparación entre juegos\n")
    L.append("| Juego | Valor inicial | Mejor primera acción de la persona | Nodos del árbol |")
    L.append("|---|---:|---|---:|")
    for v, r in res.items():
        L.append(f"| {NOMBRES_VARIANTE[v]} | {r['exp1']['valor_inicial']:+.4f} | "
                 f"{r['exp1']['mejor_primera_accion']} | {r['exp1']['nodos_arbol_completo']:,} |")

    L.append("\n### Cómo juega el PNJ (minimax vs minimax): zona de destino por turno del PNJ\n")
    L.append("Porcentaje de partidas en que el PNJ va a cada zona en su turno 1, 2 y 3.\n")
    L.append("| Juego | Turno PNJ | " + " | ".join(NOMBRES_ZONA) + " |")
    L.append("|---|---:|" + "---:|" * len(NOMBRES_ZONA))
    for v, r in res.items():
        zt = r["exp2"]["zona_por_turno"][str(PNJ)]
        for t in ("1", "2", "3"):
            tot = sum(zt[t].values())
            celdas = [f"{100 * zt[t].get(str(z), 0) / tot:.1f}%" for z in range(len(NOMBRES_ZONA))]
            L.append(f"| {NOMBRES_VARIANTE[v]} | {t} | " + " | ".join(celdas) + " |")

    L.append("\n### Pesca del PNJ en Arrecife y Mar abierto (promedio por partida)\n")
    L.append("| Juego | Acciones con pesca | Pesca en Arrecife o Mar abierto | Pesca en Mar abierto |")
    L.append("|---|---:|---:|---:|")
    for v, r in res.items():
        e2 = r["exp2"]
        L.append(f"| {NOMBRES_VARIANTE[v]} | {e2['pescas_por_partida'][str(PNJ)]:.3f} | "
                 f"{e2['arrecife_mar_por_partida'][str(PNJ)]:.3f} | "
                 f"{e2['mar_por_partida'][str(PNJ)]:.3f} |")

    if "A" in res:
        e2 = res["A"]["exp2"]
        L.append("\n### Variante A: uso de la carnada (minimax vs minimax)\n")
        for jug, nombre in ((PNJ, "PNJ"), (PERSONA, "Persona")):
            usos = e2["carnada_uso"][str(jug)]
            total = e2["carnada_total"][jug]
            L.append(f"**{nombre}**: usa la carnada en {100 * total / e2['partidas']:.1f}% de las partidas.\n")
            L.append("| Su turno | " + " | ".join(NOMBRES_ZONA[1:]) + " |")
            L.append("|---:|" + "---:|" * 4)
            for t in (1, 2, 3):
                celdas = [f"{100 * usos.get(f'{t}|{z}', 0) / e2['partidas']:.1f}%" for z in range(1, 5)]
                L.append(f"| {t} | " + " | ".join(celdas) + " |")
            L.append("")
        L.append("(Porcentaje de partidas en que la carnada se gasta en ese turno y zona.)")
    return "\n".join(L) + "\n"


# --------------------------------------------------------------------------- #
# Programa principal
# --------------------------------------------------------------------------- #

def main():
    ap = argparse.ArgumentParser(description="Experimentos 1-4 de Pesca en el Pacífico")
    ap.add_argument("--partidas", type=int, default=10000, help="partidas del exp. 2 (>= 10000)")
    ap.add_argument("--partidas3", type=int, default=1000, help="partidas por combinación del exp. 3")
    ap.add_argument("--semilla", type=int, default=2026)
    ap.add_argument("--variantes", nargs="+", choices=["base", "A", "B"], default=["base", "A", "B"])
    ap.add_argument("--salida", default="resultados")
    args = ap.parse_args()

    resultados = {}
    for v in args.variantes:
        print(f"\n=== {NOMBRES_VARIANTE[v]} ===", flush=True)
        juego = Juego(v)
        motor = Minimax(juego)               # un solo motor: la memoria se reutiliza

        print("  Experimento 1 ...", flush=True)
        e1 = experimento1(juego, motor)
        print(f"    valor inicial = {e1['valor_inicial']:+.6f}; "
              f"mejor primera acción: {e1['mejor_primera_accion']}", flush=True)

        print(f"  Experimento 2 ({args.partidas:,} partidas) ...", flush=True)
        e2 = experimento2(juego, motor, args.partidas, args.semilla, e1["valor_inicial"])
        print(f"    promedio = {e2['promedio']:+.4f} +- {e2['error_estandar']:.4f} "
              f"(teórico {e1['valor_inicial']:+.4f})", flush=True)

        print(f"  Experimento 3 ({args.partidas3:,} partidas x 6 combinaciones) ...", flush=True)
        e3 = experimento3(juego, motor, args.partidas3, args.semilla)

        resultados[v] = {"exp1": e1, "exp2": e2, "exp3": e3}

    os.makedirs(args.salida, exist_ok=True)
    with open(os.path.join(args.salida, "resultados.json"), "w", encoding="utf-8") as f:
        json.dump(resultados, f, indent=2, ensure_ascii=False)
    md = a_markdown(resultados, args.partidas, args.partidas3, args.semilla)
    with open(os.path.join(args.salida, "resultados.md"), "w", encoding="utf-8") as f:
        f.write(md)
    print(f"\nListo. Resultados en {args.salida}/resultados.md y resultados.json")


if __name__ == "__main__":
    main()
