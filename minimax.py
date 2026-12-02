"""
minimax.py -- MINIMAX CON DECISIONES ALEATORIAS (expectiminimax).

Este es el ÚNICO código de búsqueda: sirve para el juego base y para las variantes.
Solo conoce la interfaz del juego (acciones, resultados, es_terminal, utilidad,
jugador, clave); nunca mira las reglas concretas.

Tres tipos de nodo (sección 4 del enunciado), SIEMPRE desde el punto de vista del PNJ:

    MAX  (juega el PNJ)     : valor = el mayor valor entre sus acciones.
    MIN  (juega la persona) : valor = el menor valor entre sus acciones.
    AZAR (el dado)          : valor = suma de P(resultado) * valor(estado siguiente).

Cada acción es un nodo de azar (si no tiene dado, es un azar con un solo resultado
de probabilidad 1). La búsqueda llega SIEMPRE hasta el final de la partida:
no hay corte por profundidad ni función de evaluación; las hojas valen +1, 0 o -1.

Optimización (tabla de transposición): si dos caminos distintos llegan al mismo
estado, su valor se calcula una sola vez y se guarda en 'memo'. Esto NO cambia el
resultado (el valor de un estado solo depende del estado). Para poder reportar el
tamaño del ÁRBOL COMPLETO (como si no hubiera memo) cada entrada guarda también
el número de nodos de su subárbol.
"""

from typing import List, NamedTuple, Tuple

from juego import PERSONA, PNJ, Accion, Estado, Juego

EPS = 1e-9   # tolerancia para comparar valores en punto flotante (empates)


class ResultadoAccion(NamedTuple):
    """Evaluación de una acción en un nodo de decisión."""
    accion: Accion
    valor: float        # valor esperado (desde el punto de vista del PNJ)
    nodos: int          # nodos del subárbol de esa acción (árbol completo)


class Minimax:
    """Motor de búsqueda minimax con nodos de azar y memoización."""

    def __init__(self, juego: Juego):
        self.juego = juego
        self.memo = {}                 # clave de estado -> (valor, nodos_del_subarbol)
        self.estados_expandidos = 0    # nodos de decisión realmente calculados (únicos)
        self.consultas_memo = 0        # veces que se reutilizó un valor guardado

    def reiniciar(self):
        """Vacía la memoria y los contadores (búsqueda "desde cero")."""
        self.memo.clear()
        self.estados_expandidos = 0
        self.consultas_memo = 0

    # ------------------------------------------------------------------ #
    # Valor de un estado
    # ------------------------------------------------------------------ #

    def valor(self, e: Estado) -> Tuple[float, int]:
        """
        Valor minimax del estado 'e' y tamaño de su árbol completo (en nodos).
        Cuenta como nodos: cada estado (decisión u hoja) y cada nodo de azar.
        """
        juego = self.juego

        # Caso base: partida terminada -> utilidad (+1, 0, -1).
        if juego.es_terminal(e):
            return float(juego.utilidad(e)), 1

        # Memoización: ¿ya calculamos un estado equivalente?
        clave = juego.clave(e)
        guardado = self.memo.get(clave)
        if guardado is not None:
            self.consultas_memo += 1
            return guardado

        self.estados_expandidos += 1
        # Nodo MAX si mueve el PNJ, nodo MIN si mueve la persona.
        maximiza = (juego.jugador(e) == PNJ)

        mejor = None
        nodos = 1                                   # este nodo de decisión
        for accion in juego.acciones(e):
            v_accion, n_accion = self._valor_accion(e, accion)
            nodos += n_accion
            if (mejor is None
                    or (maximiza and v_accion > mejor)
                    or (not maximiza and v_accion < mejor)):
                mejor = v_accion

        self.memo[clave] = (mejor, nodos)
        return mejor, nodos

    def _valor_accion(self, e: Estado, accion: Accion) -> Tuple[float, int]:
        """
        Nodo de AZAR de una acción: esperanza (suma ponderada por probabilidad exacta)
        del valor de los estados siguientes. Devuelve (valor, nodos del subárbol).
        """
        esperado = 0.0
        nodos = 1                                   # el propio nodo de azar
        for prob, siguiente in self.juego.resultados(e, accion):
            v, n = self.valor(siguiente)
            esperado += prob * v
            nodos += n
        return esperado, nodos

    # ------------------------------------------------------------------ #
    # Elegir acción
    # ------------------------------------------------------------------ #

    def evaluar_acciones(self, e: Estado) -> List[ResultadoAccion]:
        """Valor de cada acción legal del jugador que mueve en 'e'."""
        resultado = []
        for accion in self.juego.acciones(e):
            v, n = self._valor_accion(e, accion)
            resultado.append(ResultadoAccion(accion, v, n))
        return resultado

    def _ventaja_inmediata(self, e: Estado, accion: Accion) -> float:
        """
        Criterio de DESEMPATE: diferencia de puntos esperada (PNJ - persona)
        justo después de esa acción. Es un cálculo de un solo paso, no una
        función de evaluación de la búsqueda (que sigue llegando al final).
        """
        return sum(p * (s.puntos[PNJ] - s.puntos[PERSONA])
                   for p, s in self.juego.resultados(e, accion))

    def elegir(self, e: Estado) -> Tuple[Accion, List[ResultadoAccion]]:
        """
        Escoge la mejor acción para el jugador que mueve en 'e':
          * PNJ (MAX)      -> acción de mayor valor.
          * persona (MIN)  -> acción de menor valor (juega lo mejor posible).

        Regla de desempate (documentada, requisito 5.1.4): entre las acciones con
        el mismo valor (diferencia <= EPS) se prefiere la que deja la mejor
        diferencia de puntos esperada para quien decide (el PNJ la maximiza, la
        persona la minimiza). Si aún hay empate, gana la primera en el orden fijo
        de Juego.acciones(). Así la decisión es determinista y repetible.

        Devuelve (acción elegida, evaluación de todas las acciones).
        """
        evaluadas = self.evaluar_acciones(e)
        maximiza = (self.juego.jugador(e) == PNJ)
        valores = [r.valor for r in evaluadas]
        mejor_valor = max(valores) if maximiza else min(valores)
        candidatas = [r for r in evaluadas if abs(r.valor - mejor_valor) <= EPS]

        if len(candidatas) > 1:
            def ventaja(r):                      # redondeo para evitar ruido de flotantes
                return round(self._ventaja_inmediata(e, r.accion), 9)
            elegida = (max(candidatas, key=ventaja) if maximiza
                       else min(candidatas, key=ventaja))   # max/min devuelven la 1.ª
        else:
            elegida = candidatas[0]
        return elegida.accion, evaluadas
