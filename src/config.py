"""
config.py
=========
Parámetros físicos del sistema de vaciado de tanque (tinaco doméstico).
Todos los valores están en unidades SI (metros, segundos, kg).

Autor: Proyecto EDO - Vaciado de Tanque
Referencia: Ley de Torricelli, Mecánica de Fluidos
"""

import numpy as np

# ---------------------------------------------------------------------------
# PARÁMETROS GEOMÉTRICOS DEL TANQUE (tinaco doméstico típico: 1100 litros)
# ---------------------------------------------------------------------------
DIAMETRO_TANQUE_M  = 1.10          # Diámetro interno del tanque [m]
AREA_TANQUE        = np.pi * (DIAMETRO_TANQUE_M / 2) ** 2  # A_T [m²]

DIAMETRO_ORIFICIO_M = 0.019        # Diámetro del orificio de salida ≈ 3/4" [m]
AREA_ORIFICIO       = np.pi * (DIAMETRO_ORIFICIO_M / 2) ** 2  # A_o [m²]

# ---------------------------------------------------------------------------
# PARÁMETROS FÍSICOS
# ---------------------------------------------------------------------------
G               = 9.81             # Aceleración gravitacional [m/s²]
CD              = 0.62             # Coeficiente de descarga (orificio de borde agudo)
ALTURA_INICIAL  = 1.20             # h₀: altura inicial del fluido [m]

# ---------------------------------------------------------------------------
# CONSTANTE COMPUESTA k = (c_d * A_o / A_T) * sqrt(2g)
# Permite simplificar la EDO: dh/dt = -k * sqrt(h)
# ---------------------------------------------------------------------------
K = (CD * AREA_ORIFICIO / AREA_TANQUE) * np.sqrt(2 * G)

# ---------------------------------------------------------------------------
# TIEMPO DE VACIADO TEÓRICO (solución analítica)
# t_vacio = 2 * sqrt(h0) / k
# ---------------------------------------------------------------------------
T_VACIO_TEORICO = 2 * np.sqrt(ALTURA_INICIAL) / K

# ---------------------------------------------------------------------------
# PARÁMETROS DE SIMULACIÓN
# ---------------------------------------------------------------------------
T_INICIO  = 0.0
T_FIN     = T_VACIO_TEORICO * 1.05     # 5% extra para observar h=0 estabilizado
N_PUNTOS  = 1000                        # Resolución temporal de la simulación

# ---------------------------------------------------------------------------
# PARÁMETROS DEL MODELO PREDICTIVO (consumo doméstico)
# ---------------------------------------------------------------------------
CONSUMO_LITROS_POR_DIA    = 150        # Litros consumidos por persona/día (CONAGUA)
PERSONAS_EN_HOGAR         = 4          # Número de habitantes
LITROS_TOTALES_TANQUE     = 1100       # Capacidad total del tinaco [L]
M3_POR_LITRO              = 0.001      # Factor de conversión

if __name__ == "__main__":
    print("=== PARÁMETROS DEL SISTEMA ===")
    print(f"  Área del tanque   A_T = {AREA_TANQUE:.6f} m²")
    print(f"  Área del orificio A_o = {AREA_ORIFICIO:.6f} m²")
    print(f"  Constante k           = {K:.6f} m^(1/2)/s")
    print(f"  Tiempo de vaciado     = {T_VACIO_TEORICO:.2f} s  ({T_VACIO_TEORICO/60:.2f} min)")
