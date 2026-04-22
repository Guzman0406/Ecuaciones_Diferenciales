"""
animacion.py
============
Genera una animación GIF del proceso de vaciado del tanque.

La visualización representa:
  - El perfil lateral del tanque (tinaco cilíndrico)
  - El nivel del agua descendiendo en tiempo real
  - El flujo de salida por el orificio inferior
  - Indicadores numéricos de tiempo y altura actual

Biblioteca utilizada: matplotlib.animation.FuncAnimation
Exportación: PillowWriter (formato GIF)

Autor: Proyecto EDO - Vaciado de Tanque
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.animation import FuncAnimation, PillowWriter
from pathlib import Path

from config import ALTURA_INICIAL, T_VACIO_TEORICO, K, LITROS_TOTALES_TANQUE
from modelo import solucion_analitica

OUTPUT_DIR = Path(__file__).parent.parent / "output" / "gif"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# PARÁMETROS DE ANIMACIÓN
# ---------------------------------------------------------------------------
N_FRAMES   = 120        # Número de fotogramas del GIF
FPS        = 20         # Fotogramas por segundo (duración total ≈ 6 s)
DPI_GIF    = 100        # Resolución del GIF de salida

# Dimensiones del tanque en el canvas (coordenadas de figura, no físicas)
TANK_X     = 0.25       # Posición X izquierda del tanque [fracción del canvas]
TANK_W     = 0.50       # Ancho del tanque en el canvas
TANK_Y     = 0.10       # Posición Y base del tanque
TANK_H     = 0.72       # Altura total del tanque en el canvas


def crear_animacion(nombre_archivo: str = "vaciado_tanque.gif") -> str:
    """
    Genera y guarda la animación GIF del vaciado del tanque.

    Diseño de la animación:
      - Fondo: gris claro, estilo técnico/ingenieril
      - Tanque: rectángulo con borde negro y tapa abierta
      - Agua: rectángulo azul relleno cuya altura varía con h(t)
      - Orificio: punto rojo en la base del tanque
      - Chorro: línea animada que simula el flujo de salida
      - Panel info: muestra tiempo, altura y porcentaje de llenado

    Parámetros
    ----------
    nombre_archivo : str — Nombre del archivo GIF de salida

    Retorna
    -------
    str — Ruta absoluta del archivo generado
    """
    # Vector de tiempos para la animación (cubre hasta el vaciado + 5%)
    t_frames = np.linspace(0, T_VACIO_TEORICO * 1.02, N_FRAMES)
    h_frames = solucion_analitica(t_frames)

    # --- Configuración del lienzo ---
    fig, ax = plt.subplots(figsize=(6, 8))
    fig.patch.set_facecolor('#F0F3F4')
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_aspect('equal')
    ax.axis('off')

    # --- Elementos estáticos (se dibujan una sola vez) ---

    # Título del panel
    ax.text(0.5, 0.96, 'Simulación: Vaciado de Tanque',
            ha='center', va='top', fontsize=13, fontweight='bold',
            color='#2C3E50', transform=ax.transAxes)
    ax.text(0.5, 0.92, 'Ley de Torricelli — EDO: dh/dt = -k√h',
            ha='center', va='top', fontsize=9, color='#7F8C8D',
            transform=ax.transAxes, style='italic')

    # Pared exterior del tanque (rectángulo gris oscuro)
    pared = patches.FancyBboxPatch(
        (TANK_X - 0.015, TANK_Y - 0.012),
        TANK_W + 0.030, TANK_H + 0.012,
        boxstyle="round,pad=0.005",
        facecolor='#BDC3C7', edgecolor='#2C3E50', linewidth=2.5
    )
    ax.add_patch(pared)

    # Fondo del tanque (interior)
    interior = patches.Rectangle(
        (TANK_X, TANK_Y), TANK_W, TANK_H,
        facecolor='#ECF0F1', edgecolor='none'
    )
    ax.add_patch(interior)

    # Marcas de escala (nivel) en el tanque — cada 20% de altura
    for nivel in np.linspace(0, 1, 6):
        y_marca = TANK_Y + nivel * TANK_H
        ax.plot([TANK_X, TANK_X + 0.06], [y_marca, y_marca],
                color='#95A5A6', linewidth=0.8, zorder=3)
        ax.plot([TANK_X + TANK_W - 0.06, TANK_X + TANK_W],
                [y_marca, y_marca],
                color='#95A5A6', linewidth=0.8, zorder=3)
        ax.text(TANK_X - 0.08, y_marca,
                f'{nivel * ALTURA_INICIAL:.2f}m',
                ha='right', va='center', fontsize=7, color='#7F8C8D')

    # Orificio de salida (círculo rojo en la base)
    orificio = plt.Circle(
        (TANK_X + TANK_W / 2, TANK_Y - 0.012),
        radius=0.018,
        facecolor='#C0392B', edgecolor='#922B21', linewidth=1.5, zorder=5
    )
    ax.add_patch(orificio)
    ax.text(TANK_X + TANK_W / 2 + 0.06, TANK_Y - 0.015,
            'Orificio', fontsize=8, va='center', color='#C0392B')

    # --- Elementos dinámicos (se actualizan por frame) ---

    # Agua dentro del tanque
    agua_patch = patches.Rectangle(
        (TANK_X + 0.005, TANK_Y + 0.005),
        TANK_W - 0.010, TANK_H * (ALTURA_INICIAL / ALTURA_INICIAL) - 0.010,
        facecolor='#3498DB', edgecolor='none', alpha=0.80, zorder=2
    )
    ax.add_patch(agua_patch)

    # Superficie del agua (efecto de ola — línea azul marino)
    superficie_line, = ax.plot([], [], color='#1A5276', linewidth=2.5, zorder=4)

    # Chorro de salida (puntos animados simulando flujo)
    n_puntos_chorro = 8
    chorro_scatter = ax.scatter([], [], s=18, c='#2980B9',
                                alpha=0.7, zorder=5)

    # Panel de información (caja de texto dinámica)
    info_box = ax.text(
        0.5, 0.055, '',
        ha='center', va='center', fontsize=10,
        fontweight='bold', color='#2C3E50',
        transform=ax.transAxes,
        bbox=dict(boxstyle='round,pad=0.4', facecolor='white',
                  edgecolor='#BDC3C7', alpha=0.9)
    )

    # Barra de progreso de vaciado
    barra_bg = patches.Rectangle(
        (0.1, 0.03), 0.80, 0.022,
        facecolor='#D5D8DC', edgecolor='#BDC3C7',
        linewidth=1, transform=ax.transAxes, zorder=4
    )
    ax.add_patch(barra_bg)
    barra_prog = patches.Rectangle(
        (0.1, 0.03), 0.0, 0.022,
        facecolor='#3498DB', edgecolor='none',
        linewidth=0, transform=ax.transAxes, zorder=5
    )
    ax.add_patch(barra_prog)

    # Etiqueta "Vaciado: X%"
    label_barra = ax.text(0.5, 0.041, '', ha='center', va='center',
                          fontsize=7.5, color='white', fontweight='bold',
                          transform=ax.transAxes, zorder=6)

    def init():
        """Inicialización del primer frame."""
        return agua_patch, superficie_line, chorro_scatter, info_box, \
               barra_prog, label_barra

    def actualizar(frame: int):
        """
        Función de actualización por frame.
        Recalcula posición del agua, chorro y textos informativos.

        frame : int — Índice del fotograma actual (0 a N_FRAMES-1)
        """
        t_actual = t_frames[frame]
        h_actual = h_frames[frame]

        # Fracción de llenado [0..1]
        fraccion = max(h_actual / ALTURA_INICIAL, 0.0)

        # ---- Actualizar nivel de agua ----
        h_canvas = fraccion * (TANK_H - 0.010)
        agua_patch.set_height(max(h_canvas, 0.0))

        # ---- Superficie del agua con efecto de ola ----
        y_sup = TANK_Y + 0.005 + h_canvas
        x_sup = np.linspace(TANK_X + 0.005, TANK_X + TANK_W - 0.005, 60)
        # Amplitud de ola proporcional al caudal (disminuye al vaciarse)
        amp = 0.004 * fraccion * np.sin(frame * 0.4)
        y_sup_arr = y_sup + amp * np.sin(np.linspace(0, 4 * np.pi, 60))
        superficie_line.set_data(x_sup, y_sup_arr)

        # ---- Chorro de salida ----
        if h_actual > 0.001:
            # Velocidad de salida: v = c_d * sqrt(2*g*h)
            v_salida = K * np.sqrt(h_actual) * 15  # Escala visual
            x_chorro = TANK_X + TANK_W / 2 + v_salida * \
                       np.linspace(0, 0.15, n_puntos_chorro) * \
                       np.random.uniform(0.85, 1.15, n_puntos_chorro)
            # Trayectoria parabólica del chorro
            t_proj   = np.linspace(0, 0.18, n_puntos_chorro)
            y_chorro = TANK_Y - 0.012 - 0.5 * 9.81 * (t_proj ** 2) * 0.05
            chorro_scatter.set_offsets(np.column_stack([x_chorro, y_chorro]))
            chorro_scatter.set_alpha(min(fraccion * 1.5, 0.85))
        else:
            chorro_scatter.set_offsets(np.empty((0, 2)))

        # ---- Texto informativo ----
        volumen_litros = fraccion * LITROS_TOTALES_TANQUE
        info_str = (
            f"t = {t_actual/60:.2f} min  |  "
            f"h = {h_actual:.3f} m  |  "
            f"Vol = {volumen_litros:.0f} L"
        )
        info_box.set_text(info_str)

        # ---- Barra de progreso (vaciado) ----
        pct_vaciado = 1.0 - fraccion
        barra_prog.set_width(0.80 * pct_vaciado)
        label_barra.set_text(f'Vaciado: {pct_vaciado * 100:.1f}%')

        return agua_patch, superficie_line, chorro_scatter, info_box, \
               barra_prog, label_barra

    # --- Crear animación ---
    anim = FuncAnimation(
        fig, actualizar,
        frames=N_FRAMES,
        init_func=init,
        interval=1000 / FPS,    # Intervalo en ms entre frames
        blit=True
    )

    # --- Exportar como GIF usando Pillow ---
    ruta_gif = OUTPUT_DIR / nombre_archivo
    writer   = PillowWriter(fps=FPS, metadata={'artist': 'EDO-Tanque'})

    print(f"  Renderizando {N_FRAMES} frames a {FPS} fps...")
    anim.save(str(ruta_gif), writer=writer, dpi=DPI_GIF)
    plt.close(fig)

    print(f"  [OK] GIF guardado: {ruta_gif}  ({ruta_gif.stat().st_size / 1024:.1f} KB)")
    return str(ruta_gif)


if __name__ == "__main__":
    print("Generando animación GIF...")
    ruta = crear_animacion()
    print(f"Animación lista: {ruta}")
