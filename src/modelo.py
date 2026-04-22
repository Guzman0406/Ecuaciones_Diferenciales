"""
modelo.py
=========
Implementación del modelo matemático de vaciado de tanque.

Ecuación diferencial ordinaria (EDO):
    dh/dt = -k * sqrt(h),  h(0) = h0

Donde k = (c_d * A_o / A_T) * sqrt(2g)  [constante de vaciado]

Solución analítica:
    h(t) = (sqrt(h0) - (k/2)*t)²   para t ≤ t_vacio

Autor: Proyecto EDO - Vaciado de Tanque
"""

import numpy as np
from scipy.integrate import solve_ivp
from config import (
    K, ALTURA_INICIAL, T_INICIO, T_FIN, N_PUNTOS, T_VACIO_TEORICO
)


def edo_vaciado(t: float, h: list) -> list:
    """
    Define la EDO del vaciado: dh/dt = -k * sqrt(max(h, 0))

    Se usa max(h, 0) para evitar raíces de números negativos
    cuando el integrador numérico sobrepasa el estado h=0
    (artefacto numérico cerca del tiempo de vaciado total).

    Parámetros
    ----------
    t : float
        Tiempo actual [s] (no se usa explícitamente — EDO autónoma)
    h : list[float]
        Vector de estado: [altura actual en metros]

    Retorna
    -------
    list[float]
        Derivada [dh/dt]
    """
    h_val = max(h[0], 0.0)   # Restricción física: altura no puede ser negativa
    dhdt = -K * np.sqrt(h_val)
    return [dhdt]


def evento_tanque_vacio(t: float, h: list) -> float:
    """
    Evento de terminación para el integrador: detecta h = 0.
    solve_ivp detiene la integración cuando esta función cruza cero.
    """
    return h[0]


# Configurar el evento como terminal y con detección de cruce descendente
evento_tanque_vacio.terminal  = True
evento_tanque_vacio.direction = -1   # Solo cruce descendente (h → 0)


def resolver_numericamente() -> tuple:
    """
    Resuelve la EDO numéricamente usando el método RK45 (Runge-Kutta
    de orden 4-5 con control adaptativo de paso) implementado en scipy.

    Se eligió RK45 por ser robusto para EDOs no lineales suaves y
    ofrecer control automático del error de truncamiento local.

    Retorna
    -------
    tuple: (t_num, h_num)
        t_num : np.ndarray — vector de tiempo [s]
        h_num : np.ndarray — vector de altura [m]
    """
    t_eval = np.linspace(T_INICIO, T_FIN, N_PUNTOS)

    solucion = solve_ivp(
        fun       = edo_vaciado,
        t_span    = (T_INICIO, T_FIN),
        y0        = [ALTURA_INICIAL],
        method    = 'RK45',
        t_eval    = t_eval,
        events    = evento_tanque_vacio,
        rtol      = 1e-8,    # Tolerancia relativa estricta
        atol      = 1e-10,   # Tolerancia absoluta estricta
        dense_output = True
    )

    # Recortar la solución hasta el evento (h=0) si fue detectado
    t_num = solucion.t
    h_num = np.maximum(solucion.y[0], 0.0)   # Garantizar h ≥ 0

    return t_num, h_num


def solucion_analitica(t: np.ndarray) -> np.ndarray:
    """
    Calcula la solución analítica exacta de la EDO.

    h(t) = (sqrt(h0) - (k/2)*t)²  para t ∈ [0, t_vacio]
         = 0                        para t > t_vacio

    Parámetros
    ----------
    t : np.ndarray
        Vector de tiempos [s]

    Retorna
    -------
    np.ndarray
        Altura del fluido en cada instante [m]
    """
    interior = np.sqrt(ALTURA_INICIAL) - (K / 2.0) * t
    h_analitica = np.where(interior > 0, interior ** 2, 0.0)
    return h_analitica


def calcular_caudal(h: np.ndarray) -> np.ndarray:
    """
    Calcula el caudal volumétrico de salida Q(t) = c_d * A_o * sqrt(2g*h).

    Parámetros
    ----------
    h : np.ndarray — Altura del fluido [m]

    Retorna
    -------
    np.ndarray — Caudal [m³/s]
    """
    from config import CD, AREA_ORIFICIO, G
    return CD * AREA_ORIFICIO * np.sqrt(2 * G * np.maximum(h, 0.0))


if __name__ == "__main__":
    t_num, h_num = resolver_numericamente()
    h_analitica  = solucion_analitica(t_num)

    error_max = np.max(np.abs(h_num - h_analitica))
    print(f"Error máximo numérico vs analítico: {error_max:.2e} m")
    print(f"Tiempo de vaciado numérico:  {t_num[-1]:.2f} s")
    print(f"Tiempo de vaciado analítico: {T_VACIO_TEORICO:.2f} s")
