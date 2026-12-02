"""
juego.py -- LÓGICA DEL JUEGO "Pesca en el Pacífico".

Este módulo contiene SOLO las reglas: no sabe nada de minimax ni de la consola.
Implementa el juego base y las dos variantes:

    "base" : juego base (sección 2 del enunciado)
    "A"    : carnada      (sección 3.1)
    "B"    : mal tiempo   (sección 3.2)

Representación del estado
-------------------------
El estado es una tupla inmutable (NamedTuple) para poder usarlo como llave de
diccionario (memoización en minimax):

    turno   : 0..6. Turnos ya jugados. Si turno == 6 la partida terminó.
              Turno par  -> juega la PERSONA (empieza ella).
              Turno impar-> juega el PNJ.
    pos     : (zona_persona, zona_pnj)
    peces   : peces que quedan en cada zona (indexado por zona; el puerto tiene 0)
    puntos  : (puntos_persona, puntos_pnj)
    red     : (1 si la persona todavía tiene su red, 1 si el PNJ todavía tiene la suya)
    carnada : (carnadas de la persona, carnadas del PNJ)  [solo > 0 en variante A]

Toda la aleatoriedad del juego (dados) se describe de dos maneras coherentes:
  * resultados(estado, accion): distribución EXACTA de probabilidades (la usa minimax).
  * tirar(estado, accion, rng): lanza los dados de verdad (la usa la partida real).
Ambas usan las mismas funciones internas (_capturas, _cerrar), así que no pueden
contradecirse.
"""

from collections import Counter
from typing import List, NamedTuple, Tuple

# --------------------------------------------------------------------------- #
# Constantes del juego
# --------------------------------------------------------------------------- #

PERSONA, PNJ = 0, 1                      # índices de los jugadores
PUERTO, MANGLAR, BAHIA, ARRECIFE, MAR = range(5)   # índices de las zonas
NOMBRES_ZONA = ["Puerto", "Manglar", "Bahía", "Arrecife", "Mar abierto"]
NOMBRES_JUGADOR = ["Persona", "PNJ"]

PUNTOS_POR_PEZ = (0, 1, 2, 3, 4)         # puntos que da cada pez, por zona
PECES_INICIALES = (0, 3, 3, 4, 1)        # peces al inicio, por zona
# Número mínimo del d6 para capturar con anzuelo (sin estorbo ni carnada).
# En el puerto no se pesca: se pone 7 (= imposible) por seguridad.
UMBRAL_ANZUELO = (7, 2, 3, 4, 6)

# Mapa: qué zonas son vecinas (las líneas del dibujo del enunciado).
VECINOS = {
    PUERTO:   (MANGLAR, BAHIA),
    MANGLAR:  (PUERTO, ARRECIFE),
    BAHIA:    (PUERTO, ARRECIFE),
    ARRECIFE: (MANGLAR, BAHIA, MAR),
    MAR:      (ARRECIFE,),
}

TURNOS_TOTALES = 6
VARIANTES = ("base", "A", "B")
ZONAS_TORMENTA = (ARRECIFE, MAR)         # variante B: donde puede haber tormenta
PROB_TORMENTA = 0.25                     # d4 == 1


# --------------------------------------------------------------------------- #
# Tipos
# --------------------------------------------------------------------------- #

class Estado(NamedTuple):
    """Estado completo y autocontenido de la partida (inmutable y hasheable)."""
    turno: int
    pos: Tuple[int, int]
    peces: Tuple[int, ...]
    puntos: Tuple[int, int]
    red: Tuple[int, int]
    carnada: Tuple[int, int]


class Accion(NamedTuple):
    """
    Una decisión = navegar + pescar (se deciden juntas, como pide el enunciado).

    destino : zona a la que se queda/navega la lancha.
    pesca   : "ninguna"  -> no pesca (puerto o zona sin peces)
              "anzuelo"  -> anzuelo (d6)
              "carnada"  -> anzuelo gastando la carnada (solo variante A)
              "red"      -> red (d4), una sola vez por partida
    """
    destino: int
    pesca: str


def _set(par, i, valor):
    """Devuelve una copia del par (a, b) cambiando la posición i por 'valor'."""
    return (valor, par[1]) if i == 0 else (par[0], valor)


# --------------------------------------------------------------------------- #
# El juego
# --------------------------------------------------------------------------- #

class Juego:
    """Reglas del juego para una variante dada ("base", "A" o "B")."""

    def __init__(self, variante: str = "base"):
        if variante not in VARIANTES:
            raise ValueError(f"Variante desconocida: {variante!r}")
        self.variante = variante

    # ---------------------------- estado y turnos --------------------------- #

    def estado_inicial(self) -> Estado:
        """Ambas lanchas en el puerto, 0 puntos, red disponible; carnada solo en A."""
        carnada = 1 if self.variante == "A" else 0
        return Estado(
            turno=0,
            pos=(PUERTO, PUERTO),
            peces=PECES_INICIALES,
            puntos=(0, 0),
            red=(1, 1),
            carnada=(carnada, carnada),
        )

    def es_terminal(self, e: Estado) -> bool:
        return e.turno >= TURNOS_TOTALES

    def jugador(self, e: Estado) -> int:
        """Quién mueve: turno par = persona (empieza), impar = PNJ."""
        return e.turno % 2

    def utilidad(self, e: Estado) -> int:
        """
        Valor de un estado final DESDE EL PUNTO DE VISTA DEL PNJ:
        +1 si gana el PNJ, -1 si gana la persona, 0 si empatan.
        """
        dif = e.puntos[PNJ] - e.puntos[PERSONA]
        return (dif > 0) - (dif < 0)

    def clave(self, e: Estado):
        """
        Llave canónica del estado para la memoización de minimax.

        En el juego base y en la variante A solo importa la DIFERENCIA de puntos
        (la utilidad final solo mira quién tiene más), así que estados con la misma
        diferencia son equivalentes y se agrupan: el valor minimax es el mismo.
        En la variante B no se puede agrupar: la tormenta resta 1 punto con piso en 0,
        y eso depende de los puntos absolutos de cada lancha.
        """
        if self.variante == "B":
            return e
        return (e.turno, e.pos, e.peces, e.puntos[PNJ] - e.puntos[PERSONA],
                e.red, e.carnada)

    # -------------------------------- acciones ------------------------------ #

    def acciones(self, e: Estado) -> List[Accion]:
        """
        Acciones legales del jugador que mueve, en un orden fijo (por zona y luego
        anzuelo, carnada, red). Si el destino es el puerto o no tiene peces, la única
        forma "de pesca" es "ninguna": el turno termina sin pescar.
        Si el destino tiene peces, el jugador DEBE pescar (anzuelo o red).
        """
        jug = self.jugador(e)
        pos = e.pos[jug]
        destinos = sorted(set((pos,) + VECINOS[pos]))   # quedarse o ir a un vecino
        acciones = []
        for d in destinos:
            if d == PUERTO or e.peces[d] == 0:
                acciones.append(Accion(d, "ninguna"))
                continue
            acciones.append(Accion(d, "anzuelo"))
            if e.carnada[jug] > 0:                       # solo ocurre en la variante A
                acciones.append(Accion(d, "carnada"))
            if e.red[jug] > 0:
                acciones.append(Accion(d, "red"))
        return acciones

    # ---------------------------- mecánica de pesca ------------------------- #

    def _estorbo(self, e: Estado, jug: int, a: Accion) -> int:
        """1 si la lancha rival está en la misma zona donde se pesca, 0 si no."""
        return 1 if e.pos[1 - jug] == a.destino else 0

    def _necesario(self, e: Estado, jug: int, a: Accion) -> int:
        """
        Número mínimo del d6 para capturar con anzuelo.
            necesario = umbral de la zona + estorbo - carnada
        (<= 1 equivale a captura segura; >= 7 equivale a imposible).
        Coincide con la tabla de la sección 3.1.
        """
        carnada = 1 if a.pesca == "carnada" else 0
        return UMBRAL_ANZUELO[a.destino] + self._estorbo(e, jug, a) - carnada

    def _capturas(self, e: Estado, jug: int, a: Accion, dado: int) -> int:
        """Peces capturados dado el resultado del dado (d6 con anzuelo, d4 con red)."""
        if a.pesca in ("anzuelo", "carnada"):
            capt = 1 if dado >= self._necesario(e, jug, a) else 0
        else:  # red: d4 - 2 peces (mínimo 0); el estorbo quita 1 pez (mínimo 0)
            capt = max(0, dado - 2)
            if self._estorbo(e, jug, a):
                capt = max(0, capt - 1)
        # No se pueden capturar más peces de los que quedan.
        return min(capt, e.peces[a.destino])

    def _hay_tormenta_posible(self, a: Accion) -> bool:
        """Variante B: tras pescar en Arrecife o Mar abierto se lanza un d4 de tormenta."""
        return (self.variante == "B" and a.pesca != "ninguna"
                and a.destino in ZONAS_TORMENTA)

    def _cerrar(self, e: Estado, jug: int, a: Accion, capt: int, tormenta: bool) -> Estado:
        """
        Construye el estado siguiente: mueve la lancha, descuenta los peces
        capturados, suma puntos, gasta red/carnada y aplica la tormenta (si hubo).
        Los puntos capturados se suman ANTES de restar el punto de la tormenta.
        """
        d = a.destino
        peces = list(e.peces)
        peces[d] -= capt
        puntos_jug = e.puntos[jug] + capt * PUNTOS_POR_PEZ[d]
        pos_jug = d
        red, carnada = e.red, e.carnada
        if a.pesca == "red":
            red = _set(red, jug, 0)              # la red se gasta aunque no capture nada
        if a.pesca == "carnada":
            carnada = _set(carnada, jug, 0)      # la carnada se gasta aunque no capture
        if tormenta:
            puntos_jug = max(0, puntos_jug - 1)  # pierde 1 punto (nunca baja de 0)
            pos_jug = PUERTO                     # y es arrastrada al puerto
        return Estado(
            turno=e.turno + 1,
            pos=_set(e.pos, jug, pos_jug),
            peces=tuple(peces),
            puntos=_set(e.puntos, jug, puntos_jug),
            red=red,
            carnada=carnada,
        )

    # --------------------- distribución exacta (para minimax) --------------- #

    def resultados(self, e: Estado, a: Accion) -> List[Tuple[float, Estado]]:
        """
        NODO DE AZAR: lista de (probabilidad, estado_siguiente) con probabilidades
        EXACTAS (no se estiman con simulaciones). Los resultados del dado que dejan
        el mismo estado se juntan sumando probabilidades.
        """
        jug = self.jugador(e)
        if a.pesca == "ninguna":                       # sin dado: resultado seguro
            return [(1.0, self._cerrar(e, jug, a, 0, False))]

        caras = 6 if a.pesca in ("anzuelo", "carnada") else 4
        # Cuántas caras del dado producen cada número de peces capturados.
        por_capturas = Counter(self._capturas(e, jug, a, d) for d in range(1, caras + 1))

        salida = []
        for capt, n_caras in por_capturas.items():
            p = n_caras / caras
            if self._hay_tormenta_posible(a):
                # Segundo dado (d4): con un 1 hay tormenta.
                salida.append((p * PROB_TORMENTA, self._cerrar(e, jug, a, capt, True)))
                salida.append((p * (1 - PROB_TORMENTA), self._cerrar(e, jug, a, capt, False)))
            else:
                salida.append((p, self._cerrar(e, jug, a, capt, False)))
        return salida

    # --------------------- lanzamiento real de dados (partida) -------------- #

    def tirar(self, e: Estado, a: Accion, rng, texto: bool = False):
        """
        Ejecuta la acción lanzando los dados de verdad con el generador 'rng'
        (random.Random con semilla -> partidas repetibles).
        Devuelve (estado_siguiente, descripcion). La descripción solo se arma si
        texto=True (para no gastar tiempo en las simulaciones masivas).
        """
        jug = self.jugador(e)
        if a.pesca == "ninguna":
            return self._cerrar(e, jug, a, 0, False), "No pesca en este turno."

        descripcion = ""
        if a.pesca in ("anzuelo", "carnada"):
            dado = rng.randint(1, 6)
            capt = self._capturas(e, jug, a, dado)
            if texto:
                nec = self._necesario(e, jug, a)
                req = "imposible" if nec > 6 else ("seguro" if nec <= 1 else f"{nec} o más")
                descripcion = (f"Dado d6 = {dado} (se necesitaba {req}): "
                               + ("captura 1 pez." if capt else "no captura."))
        else:
            dado = rng.randint(1, 4)
            capt = self._capturas(e, jug, a, dado)
            if texto:
                descripcion = (f"Red, dado d4 = {dado}: captura {capt} "
                               f"pez{'es' if capt != 1 else ''}.")

        tormenta = False
        if self._hay_tormenta_posible(a):
            d_tormenta = rng.randint(1, 4)
            tormenta = (d_tormenta == 1)
            if texto:
                descripcion += (f" Dado de tormenta d4 = {d_tormenta}: "
                                + ("¡TORMENTA! pierde 1 punto y vuelve al puerto."
                                   if tormenta else "sin novedad."))
        return self._cerrar(e, jug, a, capt, tormenta), descripcion

    # --------------------------------- texto -------------------------------- #

    def describir(self, e: Estado, a: Accion) -> str:
        """Descripción legible de una acción en el estado 'e' (para la consola)."""
        jug = self.jugador(e)
        quedarse = (a.destino == e.pos[jug])
        lugar = (f"Quedarse en {NOMBRES_ZONA[a.destino]}" if quedarse
                 else f"Ir a {NOMBRES_ZONA[a.destino]}")
        if a.pesca == "ninguna":
            return lugar + (" (sin pesca)" if a.destino == PUERTO else " (ya no hay peces)")
        forma = {"anzuelo": "pescar con anzuelo",
                 "carnada": "pescar con anzuelo + carnada",
                 "red": "pescar con red"}[a.pesca]
        return f"{lugar} y {forma}"
