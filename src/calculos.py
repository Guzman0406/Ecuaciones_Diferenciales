"""
calculos.py - Toda la matemática y resolución numérica del tinaco.
Recibe el diccionario 'p' con los parámetros del sistema.
"""

import numpy as np
from scipy.integrate import solve_ivp
import math


def solucion_analitica(p, t_arr):
    """
    Calcula la solución exacta h(t) = (sqrt(h0) - (k/2)*t)²
    para cada valor en el arreglo t_arr.
    """
    # Paso 1: raíz de la altura inicial
    raiz_h0 = np.sqrt(p["h0"])

    # Paso 2: efecto del tiempo sobre la raíz (parte interior)
    interior = raiz_h0 - (p["k"] / 2) * t_arr

    # Paso 3: elevar al cuadrado para obtener h(t)
    h = interior ** 2

    # Paso 4: evitar valores negativos (cuando el tanque ya se vació)
    return np.maximum(h, 0)


def resolver_edo(p):
    """
    Resuelve numéricamente la EDO dh/dt = -k*sqrt(h) con RK45.
    Retorna (t_arr, h_arr) como arreglos numpy.
    """
    # Función EDO anidada — la definimos aquí para que use 'p' directamente
    def edo(t, h):
        # La EDO de Torricelli: dh/dt = -k * sqrt(h)
        return [-p["k"] * np.sqrt(max(h[0], 0))]

    # Evento para detener la integración cuando el tanque se vacíe
    def tanque_vacio(t, h):
        return h[0]
    tanque_vacio.terminal = True
    tanque_vacio.direction = -1

    # Tiempo máximo: un poco más del tiempo teórico
    t_max = p["t_vacio"] * 1.1

    sol = solve_ivp(
        edo,
        t_span=(0, t_max),
        y0=[p["h0"]],
        method="RK45",
        t_eval=np.linspace(0, t_max, 3000),
        events=tanque_vacio,
        rtol=1e-6,
        atol=1e-8
    )

    return sol.t, sol.y[0]


def calcular_caudal(p, h_arr):
    """
    Calcula el caudal Q = cd * Ao * sqrt(2 * g * h) en L/min.
    """
    # Caudal en m³/s
    Q_m3s = p["cd"] * p["Ao"] * np.sqrt(2 * p["g"] * np.maximum(h_arr, 0))

    # Convertir a litros por minuto
    Q_lmin = Q_m3s * 1000 * 60

    return Q_lmin


def escenarios_orificio(p):
    """
    Compara 3 tamaños de orificio: 1/2", 3/4" y 1".
    Retorna lista de dicts con los datos para graficar.
    """
    INCH = 0.0254  # 1 pulgada en metros

    diametros = [
        {"nombre": '1/2" (chico)',  "d": 0.5 * INCH, "color": "green"},
        {"nombre": '3/4" (normal)', "d": 0.75 * INCH, "color": "blue"},
        {"nombre": '1" (grande)',   "d": 1.0 * INCH, "color": "red"},
    ]

    lista = []
    for escenario in diametros:
        d = escenario["d"]

        # Calcular área y constante k para este diámetro
        Ao_esc = math.pi * (d / 2) ** 2
        k_esc  = (p["cd"] * Ao_esc / p["AT"]) * math.sqrt(2 * p["g"])

        # Tiempo de vaciado en minutos
        t_vacio_s   = 2 * math.sqrt(p["h0"]) / k_esc
        t_vacio_min = t_vacio_s / 60

        # Calcular h(t) analítica para este escenario
        t_arr = np.linspace(0, t_vacio_s, 500)
        raiz_h0  = math.sqrt(p["h0"])
        interior = raiz_h0 - (k_esc / 2) * t_arr
        h_arr    = np.maximum(interior, 0) ** 2

        lista.append({
            "nombre":       escenario["nombre"],
            "t_arr":        t_arr,
            "h_arr":        h_arr,
            "t_vacio_min":  t_vacio_min,
            "color":        escenario["color"]
        })

    return lista


def simular_consumo_hogar(p):
    """
    EDO combinada: vaciado por gravedad + consumo doméstico simultáneo.
    dh/dt = -k*sqrt(h) - Q_consumo/AT
    Retorna (t_arr, h_arr, volumen_litros).
    """
    # Calcular el caudal de consumo doméstico en m³/s
    total_litros = p["personas"] * p["consumo_dia"]   # litros por día
    total_m3     = total_litros * 0.001                # convertir a m³
    Q_consumo    = total_m3 / 86400                    # convertir día a segundos

    def edo_combinada(t, h):
        # Vaciado gravitacional más extracción por consumo
        vaciado  = -p["k"] * np.sqrt(max(h[0], 0))
        consumo  = -Q_consumo / p["AT"]
        return [vaciado + consumo]

    def vacio(t, h):
        return h[0]
    vacio.terminal = True
    vacio.direction = -1

    # Simular hasta 48 horas como máximo
    t_max = 48 * 3600

    sol = solve_ivp(
        edo_combinada,
        t_span=(0, t_max),
        y0=[p["h0"]],
        method="RK45",
        t_eval=np.linspace(0, t_max, 5000),
        events=vacio,
        rtol=1e-6,
        atol=1e-8
    )

    t_arr   = sol.t
    h_arr   = np.maximum(sol.y[0], 0)

    # Volumen en litros: altura * área tanque * 1000
    volumen_litros = h_arr * p["AT"] * 1000

    return t_arr, h_arr, volumen_litros
