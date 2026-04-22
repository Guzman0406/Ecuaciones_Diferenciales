"""
graficas.py - Genera las 4 gráficas PNG del proyecto.
Todas se guardan en output/graficas/ con dpi=150.
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

# Carpeta de salida — se crea si no existe
CARPETA = Path(__file__).parent.parent / "output" / "graficas"
CARPETA.mkdir(parents=True, exist_ok=True)


def grafica_altura(p, t_num, h_num, t_anal, h_anal):
    """
    Gráfica 1: Altura vs tiempo.
    Compara la solución numérica (RK45) con la solución analítica exacta.
    """
    fig, ax = plt.subplots()

    # Convertir tiempo de segundos a minutos para el eje X
    t_num_min  = t_num / 60
    t_anal_min = t_anal / 60
    tv_min     = p["t_vacio"] / 60

    ax.plot(t_anal_min, h_anal, "r--", label="Analítica exacta", linewidth=1.5)
    ax.plot(t_num_min,  h_num,  "b-",  label="Numérica RK45",    linewidth=2)
    ax.axvline(tv_min, color="green", linestyle=":", label=f"t_vacío = {tv_min:.1f} min")

    ax.set_title("Altura del fluido vs Tiempo")
    ax.set_xlabel("Tiempo [min]")
    ax.set_ylabel("Altura h [m]")
    ax.legend()
    ax.grid(alpha=0.3)

    ruta = CARPETA / "altura_vs_tiempo.png"
    fig.savefig(ruta, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return ruta


def grafica_caudal(p, t_num, h_num):
    """
    Gráfica 2: Caudal de salida vs tiempo.
    Calcula Q = cd * Ao * sqrt(2*g*h) y lo grafica en L/min.
    """
    fig, ax = plt.subplots()

    t_min = t_num / 60
    Q_m3s = p["cd"] * p["Ao"] * np.sqrt(2 * p["g"] * np.maximum(h_num, 0))
    Q_lmin = Q_m3s * 1000 * 60

    ax.plot(t_min, Q_lmin, color="purple", linewidth=2, label="Caudal Q(t)")

    ax.set_title("Caudal de salida vs Tiempo")
    ax.set_xlabel("Tiempo [min]")
    ax.set_ylabel("Caudal Q [L/min]")
    ax.legend()
    ax.grid(alpha=0.3)

    ruta = CARPETA / "caudal_vs_tiempo.png"
    fig.savefig(ruta, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return ruta


def grafica_escenarios(lista_escenarios):
    """
    Gráfica 3: Comparación de 3 diámetros de orificio.
    Muestra cuánto tarda en vaciarse el tanque según el tamaño de salida.
    """
    fig, ax = plt.subplots()

    for esc in lista_escenarios:
        t_min  = esc["t_arr"] / 60
        label  = f"{esc['nombre']} — {esc['t_vacio_min']:.1f} min"
        ax.plot(t_min, esc["h_arr"], color=esc["color"], linewidth=2, label=label)

    ax.set_title("Comparación de escenarios — diámetro de orificio")
    ax.set_xlabel("Tiempo [min]")
    ax.set_ylabel("Altura h [m]")
    ax.legend()
    ax.grid(alpha=0.3)

    ruta = CARPETA / "escenarios.png"
    fig.savefig(ruta, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return ruta


def grafica_consumo(p, t_consumo, volumen_litros):
    """
    Gráfica 4: Volumen disponible vs tiempo considerando consumo doméstico.
    Muestra una línea de reserva mínima al 10%.
    """
    fig, ax = plt.subplots()

    # Calcular cuántas horas dura el suministro (cuando el volumen llega a 0)
    t_horas = t_consumo / 3600
    horas_totales = t_horas[-1]

    ax.plot(t_horas, volumen_litros, "b-", linewidth=2,
            label=f"Volumen disponible ({p['personas']} personas)")

    # Línea de reserva mínima al 10%
    reserva = p["litros_tanque"] * 0.10
    ax.axhline(reserva, color="red", linestyle="--",
               label=f"Reserva mínima 10% ({reserva:.0f} L)")

    ax.set_title(f"Suministro doméstico — duración ≈ {horas_totales:.2f} h")
    ax.set_xlabel("Tiempo [horas]")
    ax.set_ylabel("Volumen disponible [L]")
    ax.legend()
    ax.grid(alpha=0.3)

    ruta = CARPETA / "consumo_hogar.png"
    fig.savefig(ruta, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return ruta


def generar_todas(p, resultados):
    """
    Llama a las 4 funciones de graficación y retorna la lista de rutas generadas.
    'resultados' debe tener las claves: t_num, h_num, t_anal, h_anal,
    escenarios, t_consumo, volumen_litros.
    """
    rutas = []

    rutas.append(grafica_altura(
        p,
        resultados["t_num"], resultados["h_num"],
        resultados["t_anal"], resultados["h_anal"]
    ))

    rutas.append(grafica_caudal(
        p,
        resultados["t_num"], resultados["h_num"]
    ))

    rutas.append(grafica_escenarios(resultados["escenarios"]))

    rutas.append(grafica_consumo(
        p,
        resultados["t_consumo"], resultados["volumen_litros"]
    ))

    return rutas
