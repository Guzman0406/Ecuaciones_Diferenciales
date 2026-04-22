"""
main.py
=======
Punto de entrada principal del proyecto.
Orquesta la ejecución completa del modelo de vaciado de tanque:

  1. Verificación de dependencias
  2. Resolución numérica de la EDO (RK45)
  3. Generación de gráficas estáticas
  4. Generación de animación GIF
  5. Ejecución del modelo predictivo doméstico
  6. Reporte de resultados en consola

Uso:
    $ python main.py           # Ejecución completa
    $ python main.py --no-gif  # Omitir animación (más rápido)

Autor: Proyecto EDO - Vaciado de Tanque
"""

import sys
import time
import argparse
import numpy as np
from pathlib import Path

# Agregar directorio src al path para imports relativos
sys.path.insert(0, str(Path(__file__).parent))


def verificar_dependencias() -> bool:
    """Verifica que todas las bibliotecas requeridas estén instaladas."""
    requeridas = {
        'numpy'       : 'numpy',
        'scipy'       : 'scipy',
        'matplotlib'  : 'matplotlib',
        'PIL'         : 'Pillow',
    }
    faltantes = []
    for modulo, paquete in requeridas.items():
        try:
            __import__(modulo)
        except ImportError:
            faltantes.append(paquete)

    if faltantes:
        print(f"[ERROR] Faltan dependencias: {', '.join(faltantes)}")
        print(f"  Instalar con: pip install {' '.join(faltantes)}")
        return False
    return True


def seccion(titulo: str) -> None:
    """Imprime encabezado de sección con formato."""
    print(f"\n{'='*60}")
    print(f"  {titulo}")
    print(f"{'='*60}")


def main(generar_gif: bool = True) -> None:
    """
    Función principal de orquestación.

    Parámetros
    ----------
    generar_gif : bool — Si False, omite la generación del GIF
    """
    print("\n" + "█"*60)
    print("  PROYECTO: MODELADO Y SIMULACIÓN DEL VACIADO DE TANQUE")
    print("  EDO — Ley de Torricelli")
    print("█"*60)

    if not verificar_dependencias():
        sys.exit(1)

    # ------------------------------------------------------------------
    # PASO 1: Parámetros del sistema
    # ------------------------------------------------------------------
    seccion("1. PARÁMETROS DEL SISTEMA")
    from config import (
        AREA_TANQUE, AREA_ORIFICIO, K, T_VACIO_TEORICO,
        ALTURA_INICIAL, CD
    )
    print(f"  Área del tanque    A_T = {AREA_TANQUE:.6f} m²  "
          f"({AREA_TANQUE*1e6:.2f} cm²)")
    print(f"  Área del orificio  A_o = {AREA_ORIFICIO:.6f} m²  "
          f"({AREA_ORIFICIO*1e6:.2f} cm²)")
    print(f"  Coef. de descarga  c_d = {CD}")
    print(f"  Constante k            = {K:.6f} m^(1/2)/s")
    print(f"  Altura inicial     h_0 = {ALTURA_INICIAL} m")
    print(f"  Tiempo de vaciado      = {T_VACIO_TEORICO:.2f} s  "
          f"({T_VACIO_TEORICO/60:.2f} min)")

    # ------------------------------------------------------------------
    # PASO 2: Solución numérica de la EDO
    # ------------------------------------------------------------------
    seccion("2. RESOLUCIÓN NUMÉRICA (RK45)")
    t0 = time.time()
    from modelo import resolver_numericamente, solucion_analitica, calcular_caudal
    t_num, h_num = resolver_numericamente()
    h_anal = solucion_analitica(t_num)
    elapsed = time.time() - t0

    error_max = np.max(np.abs(h_num - h_anal))
    error_rms = np.sqrt(np.mean((h_num - h_anal)**2))

    print(f"  Puntos calculados     : {len(t_num)}")
    print(f"  Tiempo de cómputo     : {elapsed*1000:.2f} ms")
    print(f"  Error máx (num-anal)  : {error_max:.2e} m")
    print(f"  Error RMS             : {error_rms:.2e} m")
    print(f"  Tiempo vaciado (num.) : {t_num[-1]:.2f} s  ({t_num[-1]/60:.2f} min)")

    # ------------------------------------------------------------------
    # PASO 3: Gráficas estáticas
    # ------------------------------------------------------------------
    seccion("3. GENERANDO GRÁFICAS")
    from graficas import (
        grafica_altura_vs_tiempo, grafica_caudal,
        grafica_combinada, grafica_escenarios
    )
    grafica_altura_vs_tiempo(t_num, h_num)
    grafica_caudal(t_num, h_num)
    grafica_combinada(t_num, h_num)
    print("  Gráficas generadas correctamente.")

    # ------------------------------------------------------------------
    # PASO 4: Animación GIF
    # ------------------------------------------------------------------
    if generar_gif:
        seccion("4. GENERANDO ANIMACIÓN GIF")
        from animacion import crear_animacion
        ruta_gif = crear_animacion("vaciado_tanque.gif")
        print(f"  GIF listo: {ruta_gif}")
    else:
        print("\n  [INFO] Generación de GIF omitida (--no-gif)")

    # ------------------------------------------------------------------
    # PASO 5: Modelo predictivo
    # ------------------------------------------------------------------
    seccion("5. MODELO PREDICTIVO DOMÉSTICO")
    from modelo_predictivo import (
        ESCENARIOS, simular_escenario_domestico,
        imprimir_reporte_predictivo, grafica_predictiva
    )
    resultados = [simular_escenario_domestico(esc) for esc in ESCENARIOS]
    imprimir_reporte_predictivo(resultados)
    grafica_predictiva(resultados)

    # ------------------------------------------------------------------
    # RESUMEN FINAL
    # ------------------------------------------------------------------
    seccion("RESUMEN DE ENTREGABLES")
    output_base = Path(__file__).parent.parent / "output"
    for archivo in sorted(output_base.rglob("*.*")):
        size_kb = archivo.stat().st_size / 1024
        print(f"  {archivo.relative_to(output_base)}  ({size_kb:.1f} KB)")

    print("\n  ✓ Proyecto completado exitosamente.\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description='Simulación de vaciado de tanque — EDO (Ley de Torricelli)'
    )
    parser.add_argument(
        '--no-gif', action='store_true',
        help='Omite la generación del GIF (útil para pruebas rápidas)'
    )
    args = parser.parse_args()
    main(generar_gif=not args.no_gif)
