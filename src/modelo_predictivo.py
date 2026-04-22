"""
modelo_predictivo.py
====================
Aplicación del modelo de vaciado a un caso de uso real:
Estimación del suministro de agua para un hogar de 4 personas
en México, con base en datos de consumo de la CONAGUA.

Escenarios analizados:
  A) Uso normal sin restricción de caudal
  B) Restricción moderada (orificio 1/2")
  C) Consumo elevado (6 personas)

El modelo calcula cuánto tiempo dura el suministro del tinaco
dado un consumo constante paralelo al vaciado gravitacional.

Autor: Proyecto EDO - Vaciado de Tanque
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
from dataclasses import dataclass

from config import (
    ALTURA_INICIAL, AREA_TANQUE, G, CD,
    CONSUMO_LITROS_POR_DIA, PERSONAS_EN_HOGAR,
    LITROS_TOTALES_TANQUE, M3_POR_LITRO
)

OUTPUT_DIR = Path(__file__).parent.parent / "output" / "graficas"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


@dataclass
class EscenarioHogar:
    """Estructura de datos para un escenario doméstico de consumo."""
    nombre           : str
    personas         : int
    litros_por_dia   : float      # Consumo per cápita [L/día]
    diametro_orificio: float      # Diámetro del orificio de salida [m]
    color            : str

    @property
    def consumo_m3_por_s(self) -> float:
        """Caudal de consumo doméstico en m³/s (asumiendo consumo constante 24h)."""
        total_litros_dia = self.personas * self.litros_por_dia
        return (total_litros_dia * M3_POR_LITRO) / (24 * 3600)

    @property
    def k_vaciado(self) -> float:
        """Constante k del vaciado por Torricelli para este escenario."""
        A_o = np.pi * (self.diametro_orificio / 2) ** 2
        return (CD * A_o / AREA_TANQUE) * np.sqrt(2 * G)


# ---------------------------------------------------------------------------
# DEFINICIÓN DE ESCENARIOS
# ---------------------------------------------------------------------------
ESCENARIOS = [
    EscenarioHogar(
        nombre            = 'Hogar estándar (4 personas, 3/4")',
        personas          = 4,
        litros_por_dia    = 150,
        diametro_orificio = 0.019,
        color             = '#2980B9'
    ),
    EscenarioHogar(
        nombre            = 'Restricción hídrica (4 personas, 1/2")',
        personas          = 4,
        litros_por_dia    = 150,
        diametro_orificio = 0.0127,
        color             = '#27AE60'
    ),
    EscenarioHogar(
        nombre            = 'Hogar numeroso (6 personas, 3/4")',
        personas          = 6,
        litros_por_dia    = 150,
        diametro_orificio = 0.019,
        color             = '#E74C3C'
    ),
]


def simular_escenario_domestico(escenario: EscenarioHogar,
                                 n_puntos: int = 1000) -> dict:
    """
    Simula el vaciado del tinaco considerando:
      1. Vaciado gravitacional (Torricelli): dh/dt = -k*sqrt(h)
      2. Consumo doméstico constante: dV/dt = -Q_consumo

    La EDO combinada es:
        dh/dt = -k*sqrt(h) - Q_consumo / A_T

    Donde Q_consumo [m³/s] es el caudal de extracción doméstica.

    Parámetros
    ----------
    escenario : EscenarioHogar
    n_puntos  : int — Resolución de la simulación

    Retorna
    -------
    dict con claves: t, h, volumen_litros, tiempo_vacio_h
    """
    from scipy.integrate import solve_ivp

    k         = escenario.k_vaciado
    Q_consumo = escenario.consumo_m3_por_s   # Extracción doméstica [m³/s]

    def edo_combinada(t, h):
        """EDO con vaciado gravitacional + extracción constante."""
        h_val = max(h[0], 0.0)
        dhdt  = -k * np.sqrt(h_val) - Q_consumo / AREA_TANQUE
        return [dhdt]

    def evento_vacio(t, h):
        return h[0]

    evento_vacio.terminal  = True
    evento_vacio.direction = -1

    # Tiempo máximo de simulación: 5 días en segundos
    T_MAX = 5 * 24 * 3600

    sol = solve_ivp(
        fun    = edo_combinada,
        t_span = (0, T_MAX),
        y0     = [ALTURA_INICIAL],
        method = 'RK45',
        events = evento_vacio,
        rtol   = 1e-7,
        atol   = 1e-9,
        max_step = 60.0   # Máximo 1 minuto entre evaluaciones
    )

    t_arr = sol.t
    h_arr = np.maximum(sol.y[0], 0.0)
    V_arr = h_arr * AREA_TANQUE * 1000   # Convertir m³ → litros

    # Tiempo de vaciado en horas
    t_vacio_h = t_arr[-1] / 3600.0

    return {
        't'              : t_arr,
        'h'              : h_arr,
        'volumen_litros' : V_arr,
        'tiempo_vacio_h' : t_vacio_h,
        'escenario'      : escenario
    }


def imprimir_reporte_predictivo(resultados: list[dict]) -> None:
    """Imprime tabla comparativa de escenarios en consola."""
    print("\n" + "="*70)
    print("  MODELO PREDICTIVO — DURACIÓN DEL SUMINISTRO DOMÉSTICO")
    print("="*70)
    print(f"  {'Escenario':<42} {'t_vaciado':>10}  {'Consumo/día':>11}")
    print("-"*70)
    for r in resultados:
        esc = r['escenario']
        consumo_dia = esc.personas * esc.litros_por_dia
        print(f"  {esc.nombre:<42} {r['tiempo_vacio_h']:>9.2f}h  {consumo_dia:>10.0f}L")
    print("="*70)


def grafica_predictiva(resultados: list[dict], guardar: bool = True) -> plt.Figure:
    """
    Genera gráfica comparativa de volumen disponible vs tiempo
    para todos los escenarios domésticos.
    """
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    # --- Izquierda: Altura vs Tiempo ---
    ax1 = axes[0]
    for r in resultados:
        t_h = r['t'] / 3600       # Convertir a horas
        ax1.plot(t_h, r['h'],
                 linewidth=2.3, color=r['escenario'].color,
                 label=r['escenario'].nombre)
        # Marcar punto de vaciado
        ax1.axvline(r['tiempo_vacio_h'], color=r['escenario'].color,
                    linestyle=':', linewidth=1.2, alpha=0.6)

    ax1.set_xlabel('Tiempo [horas]')
    ax1.set_ylabel('Altura del fluido $h(t)$ [m]')
    ax1.set_title('Altura vs Tiempo — Escenarios Domésticos')
    ax1.legend(fontsize=8.5, loc='upper right')
    ax1.set_xlim(left=0); ax1.set_ylim(bottom=0)

    # --- Derecha: Volumen disponible ---
    ax2 = axes[1]
    for r in resultados:
        t_h = r['t'] / 3600
        ax2.plot(t_h, r['volumen_litros'],
                 linewidth=2.3, color=r['escenario'].color,
                 label=f"{r['escenario'].nombre}: {r['tiempo_vacio_h']:.1f}h")
        ax2.fill_between(t_h, r['volumen_litros'],
                         alpha=0.08, color=r['escenario'].color)

    # Línea de "reserva mínima" (10% del tanque)
    reserva = LITROS_TOTALES_TANQUE * 0.10
    ax2.axhline(reserva, color='gray', linestyle='--', linewidth=1.2,
                label=f'Reserva mínima ({reserva:.0f}L)')

    ax2.set_xlabel('Tiempo [horas]')
    ax2.set_ylabel('Volumen disponible [L]')
    ax2.set_title('Volumen Disponible — Escenarios Domésticos')
    ax2.legend(fontsize=8, loc='upper right')
    ax2.set_xlim(left=0); ax2.set_ylim(bottom=0)

    plt.suptitle('Modelo Predictivo: Duración del Suministro de Agua',
                 fontsize=13, fontweight='bold', y=1.01)
    plt.tight_layout()

    if guardar:
        ruta = OUTPUT_DIR / "modelo_predictivo.png"
        fig.savefig(ruta, dpi=150, bbox_inches='tight')
        print(f"  [OK] Guardada: {ruta}")

    return fig


if __name__ == "__main__":
    print("Ejecutando modelo predictivo...")
    resultados = [simular_escenario_domestico(esc) for esc in ESCENARIOS]
    imprimir_reporte_predictivo(resultados)
    grafica_predictiva(resultados)
