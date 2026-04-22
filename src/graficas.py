"""
graficas.py
===========
Módulo de visualización para el modelo de vaciado de tanque.

Genera:
  1. Gráfica comparativa: solución numérica vs analítica (h vs t)
  2. Gráfica del caudal de salida Q(t)
  3. Figura combinada para el reporte

Autor: Proyecto EDO - Vaciado de Tanque
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')  # Backend sin GUI para entornos de servidor/CI
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from pathlib import Path

# Importar módulos propios
from config import (
    ALTURA_INICIAL, T_VACIO_TEORICO, K,
    AREA_TANQUE, LITROS_TOTALES_TANQUE
)
from modelo import resolver_numericamente, solucion_analitica, calcular_caudal

# ---------------------------------------------------------------------------
# CONFIGURACIÓN GLOBAL DE ESTILO
# ---------------------------------------------------------------------------
plt.rcParams.update({
    'font.family'       : 'DejaVu Sans',
    'font.size'         : 11,
    'axes.titlesize'    : 13,
    'axes.labelsize'    : 12,
    'legend.fontsize'   : 10,
    'figure.dpi'        : 150,
    'axes.grid'         : True,
    'grid.alpha'        : 0.3,
    'grid.linestyle'    : '--',
    'axes.spines.top'   : False,
    'axes.spines.right' : False,
})

OUTPUT_DIR = Path(__file__).parent.parent / "output" / "graficas"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def grafica_altura_vs_tiempo(t_num, h_num, guardar=True) -> plt.Figure:
    """
    Genera gráfica de Altura del fluido vs Tiempo.
    Superpone solución numérica (RK45) y analítica exacta.

    Parámetros
    ----------
    t_num   : np.ndarray — tiempos de la solución numérica [s]
    h_num   : np.ndarray — alturas de la solución numérica [m]
    guardar : bool       — si True, guarda el archivo PNG

    Retorna
    -------
    plt.Figure
    """
    # Calcular solución analítica sobre el mismo dominio temporal
    t_analitico = np.linspace(0, T_VACIO_TEORICO * 1.05, 2000)
    h_analitico = solucion_analitica(t_analitico)

    # Convertir tiempos a minutos para mejor legibilidad
    t_num_min  = t_num / 60.0
    t_anal_min = t_analitico / 60.0
    t_vac_min  = T_VACIO_TEORICO / 60.0

    fig, ax = plt.subplots(figsize=(10, 5))

    # Solución analítica como referencia de fondo
    ax.plot(t_anal_min, h_analitico,
            color='#E74C3C', linewidth=2.5, linestyle='--',
            label='Solución analítica $h(t)=(\\sqrt{h_0}-\\frac{k}{2}t)^2$',
            zorder=2)

    # Solución numérica RK45
    ax.plot(t_num_min, h_num,
            color='#2980B9', linewidth=2, linestyle='-',
            label='Solución numérica (RK45)', zorder=3, alpha=0.85)

    # Anotaciones
    ax.axvline(t_vac_min, color='#27AE60', linewidth=1.5,
               linestyle=':', label=f'$t_{{vacío}}$ = {t_vac_min:.1f} min')
    ax.axhline(ALTURA_INICIAL, color='gray', linewidth=1,
               linestyle=':', alpha=0.5, label=f'$h_0$ = {ALTURA_INICIAL} m')

    # Rellenar área bajo la curva (volumen de agua)
    ax.fill_between(t_num_min, h_num, alpha=0.12, color='#2980B9',
                    label='Volumen de agua')

    ax.set_xlabel('Tiempo [min]')
    ax.set_ylabel('Altura del fluido $h(t)$ [m]')
    ax.set_title('Vaciado de Tanque — Altura vs Tiempo\n'
                 'Comparación: Solución Analítica vs Numérica (RK45)')
    ax.legend(loc='upper right')
    ax.set_xlim(left=0)
    ax.set_ylim(bottom=0)

    plt.tight_layout()

    if guardar:
        ruta = OUTPUT_DIR / "altura_vs_tiempo.png"
        fig.savefig(ruta, dpi=150, bbox_inches='tight')
        print(f"  [OK] Guardada: {ruta}")

    return fig


def grafica_caudal(t_num, h_num, guardar=True) -> plt.Figure:
    """
    Genera gráfica del caudal volumétrico de salida Q(t) [L/min].

    Parámetros
    ----------
    t_num, h_num : np.ndarray — solución numérica

    Retorna
    -------
    plt.Figure
    """
    # Calcular caudal en m³/s y convertir a L/min
    Q_m3s   = calcular_caudal(h_num)
    Q_lmin  = Q_m3s * 1000 * 60      # Conversión: m³/s → L/min
    t_min   = t_num / 60.0

    fig, ax = plt.subplots(figsize=(10, 4))

    ax.plot(t_min, Q_lmin, color='#8E44AD', linewidth=2.5,
            label='Caudal $Q(t) = c_d A_o \\sqrt{2gh}$')
    ax.fill_between(t_min, Q_lmin, alpha=0.15, color='#8E44AD')

    ax.set_xlabel('Tiempo [min]')
    ax.set_ylabel('Caudal $Q(t)$ [L/min]')
    ax.set_title('Caudal de Salida vs Tiempo')
    ax.legend()
    ax.set_xlim(left=0)
    ax.set_ylim(bottom=0)

    # Caudal inicial
    ax.annotate(f'$Q_0$ = {Q_lmin[0]:.2f} L/min',
                xy=(t_min[0], Q_lmin[0]),
                xytext=(t_min[-1]*0.35, Q_lmin[0]*0.85),
                fontsize=10,
                arrowprops=dict(arrowstyle='->', color='gray', lw=1.2),
                color='#6C3483')

    plt.tight_layout()

    if guardar:
        ruta = OUTPUT_DIR / "caudal_vs_tiempo.png"
        fig.savefig(ruta, dpi=150, bbox_inches='tight')
        print(f"  [OK] Guardada: {ruta}")

    return fig


def grafica_combinada(t_num, h_num, guardar=True) -> plt.Figure:
    """
    Figura 2x1 combinada: altura + caudal — ideal para el reporte.
    """
    t_analitico = np.linspace(0, T_VACIO_TEORICO * 1.05, 2000)
    h_analitico = solucion_analitica(t_analitico)
    Q_lmin      = calcular_caudal(h_num) * 1000 * 60
    t_min       = t_num / 60.0
    t_vac_min   = T_VACIO_TEORICO / 60.0

    fig = plt.figure(figsize=(12, 8))
    gs  = gridspec.GridSpec(2, 1, hspace=0.38)

    # --- Panel superior: altura ---
    ax1 = fig.add_subplot(gs[0])
    ax1.plot(t_analitico/60, h_analitico, '--', color='#E74C3C',
             linewidth=2, label='Analítica')
    ax1.plot(t_min, h_num, '-', color='#2980B9',
             linewidth=2, label='RK45 (numérica)', alpha=0.85)
    ax1.fill_between(t_min, h_num, alpha=0.10, color='#2980B9')
    ax1.axvline(t_vac_min, color='#27AE60', linestyle=':', linewidth=1.5,
                label=f'$t_{{vacío}}={t_vac_min:.1f}$ min')
    ax1.set_ylabel('Altura $h(t)$ [m]')
    ax1.set_title('Modelado y Simulación del Vaciado de Tanque')
    ax1.legend(loc='upper right', fontsize=9)
    ax1.set_xlim(left=0); ax1.set_ylim(bottom=0)

    # --- Panel inferior: caudal ---
    ax2 = fig.add_subplot(gs[1])
    ax2.plot(t_min, Q_lmin, color='#8E44AD', linewidth=2,
             label='Caudal $Q(t)$')
    ax2.fill_between(t_min, Q_lmin, alpha=0.12, color='#8E44AD')
    ax2.set_xlabel('Tiempo [min]')
    ax2.set_ylabel('Caudal $Q(t)$ [L/min]')
    ax2.set_title('Caudal de Salida vs Tiempo')
    ax2.legend(loc='upper right', fontsize=9)
    ax2.set_xlim(left=0); ax2.set_ylim(bottom=0)

    plt.tight_layout()

    if guardar:
        ruta = OUTPUT_DIR / "figura_combinada.png"
        fig.savefig(ruta, dpi=150, bbox_inches='tight')
        print(f"  [OK] Guardada: {ruta}")

    return fig


def grafica_escenarios(guardar=True) -> plt.Figure:
    """
    Compara tres escenarios con diferentes diámetros de orificio:
    pequeño (1/2"), estándar (3/4") y grande (1").
    Útil para el análisis de sensibilidad del modelo predictivo.
    """
    from config import CD, AREA_TANQUE, G
    escenarios = {
        'Orificio 1/2" (12.7mm)': 0.0127,
        'Orificio 3/4" (19.0mm)': 0.019,
        'Orificio 1"    (25.4mm)': 0.0254,
    }
    colores = ['#1ABC9C', '#E74C3C', '#F39C12']

    fig, ax = plt.subplots(figsize=(10, 5))

    for (nombre, d_or), color in zip(escenarios.items(), colores):
        A_o   = np.pi * (d_or / 2) ** 2
        k_esc = (CD * A_o / AREA_TANQUE) * np.sqrt(2 * G)
        t_v   = 2 * np.sqrt(ALTURA_INICIAL) / k_esc
        t_esc = np.linspace(0, t_v, 800)
        # Solución analítica calculada directamente (sin depender de la función importada)
        interior = np.sqrt(ALTURA_INICIAL) - (k_esc / 2.0) * t_esc
        h_esc    = np.where(interior > 0, interior ** 2, 0.0)
        ax.plot(t_esc/60, h_esc, linewidth=2.2, color=color,
                label=f'{nombre} — $t_{{vac}}$={t_v/60:.1f} min')

    ax.set_xlabel('Tiempo [min]')
    ax.set_ylabel('Altura $h(t)$ [m]')
    ax.set_title('Análisis de Escenarios — Variación del Diámetro de Orificio')
    ax.legend()
    ax.set_xlim(left=0); ax.set_ylim(bottom=0)
    plt.tight_layout()

    if guardar:
        ruta = OUTPUT_DIR / "escenarios.png"
        fig.savefig(ruta, dpi=150, bbox_inches='tight')
        print(f"  [OK] Guardada: {ruta}")

    return fig


if __name__ == "__main__":
    print("Generando gráficas...")
    t_num, h_num = resolver_numericamente()
    grafica_altura_vs_tiempo(t_num, h_num)
    grafica_caudal(t_num, h_num)
    grafica_combinada(t_num, h_num)
    print("Gráficas generadas correctamente.")
