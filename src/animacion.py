"""
animacion.py - Genera el GIF animado del vaciado del tinaco.
Función principal: generar_gif(p, t_num, h_num, callback=None)
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.animation import FuncAnimation, PillowWriter
import numpy as np
from pathlib import Path

# Carpeta de salida
CARPETA = Path(__file__).parent.parent / "output" / "gif"
CARPETA.mkdir(parents=True, exist_ok=True)

# Configuración de la animación
N_FRAMES = 80
FPS      = 15

# Dimensiones del tanque en el canvas (unidades arbitrarias del dibujo)
TANQUE_X      = 0.1   # esquina inferior izquierda
TANQUE_Y      = 0.1
TANQUE_ANCHO  = 0.8
TANQUE_ALTO   = 0.75  # altura máxima que ocupa el agua en el canvas


def generar_gif(p, t_num, h_num, callback=None):
    """
    Genera la animación GIF del tinaco vaciándose.

    Parámetros:
        p        : diccionario de parámetros del sistema
        t_num    : arreglo de tiempos en segundos (de resolver_edo)
        h_num    : arreglo de alturas en metros
        callback : función opcional callback(frame_actual, total_frames)
    """
    fig, ax = plt.subplots(figsize=(4, 6))
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Dibujar el tanque (rectángulo exterior negro, sin relleno)
    tanque_rect = patches.Rectangle(
        (TANQUE_X, TANQUE_Y), TANQUE_ANCHO, TANQUE_ALTO,
        linewidth=2, edgecolor="black", facecolor="none"
    )
    ax.add_patch(tanque_rect)

    # Rectángulo azul del agua (se actualiza cada frame)
    agua_rect = patches.Rectangle(
        (TANQUE_X, TANQUE_Y), TANQUE_ANCHO, TANQUE_ALTO,
        linewidth=0, edgecolor="none", facecolor="steelblue", alpha=0.6
    )
    ax.add_patch(agua_rect)

    # Marcas de nivel al 25%, 50%, 75%
    for pct in [0.25, 0.50, 0.75]:
        y_marca = TANQUE_Y + pct * TANQUE_ALTO
        ax.plot(
            [TANQUE_X, TANQUE_X + TANQUE_ANCHO], [y_marca, y_marca],
            color="gray", linewidth=0.8, linestyle="--", alpha=0.5
        )

    # Texto de información (se actualiza cada frame)
    txt = ax.text(0.5, 0.92, "", ha="center", va="center",
                  fontsize=10, fontfamily="monospace")

    # Pequeño círculo rojo en la base para indicar flujo de salida
    circulo_flujo = patches.Circle(
        (TANQUE_X + TANQUE_ANCHO + 0.03, TANQUE_Y + 0.02),
        radius=0.025, color="red", alpha=0.8
    )
    ax.add_patch(circulo_flujo)

    # Tiempos del frame: de 0 al último tiempo registrado, en N_FRAMES pasos
    t_frames = np.linspace(0, t_num[-1], N_FRAMES)
    h0 = p["h0"]

    def actualizar(frame):
        # Obtener altura actual interpolando en los datos numéricos
        t_actual = t_frames[frame]
        h_actual = np.interp(t_actual, t_num, h_num)

        # Calcular qué fracción del canvas ocupa el agua
        fraccion  = h_actual / h0 if h0 > 0 else 0
        alto_agua = fraccion * TANQUE_ALTO

        # Actualizar rectángulo del agua
        agua_rect.set_height(max(alto_agua, 0))

        # Actualizar texto
        t_min = t_actual / 60
        txt.set_text(f"t = {t_min:.2f} min | h = {h_actual:.3f} m")

        # Mostrar u ocultar el círculo de flujo
        circulo_flujo.set_visible(h_actual > 0.01)

        # Llamar al callback si existe (para la barra de progreso)
        if callback is not None:
            callback(frame + 1, N_FRAMES)

        return [agua_rect, txt, circulo_flujo]

    anim = FuncAnimation(
        fig, actualizar,
        frames=N_FRAMES,
        interval=1000 // FPS,
        blit=True
    )

    ruta = CARPETA / "vaciado_tanque.gif"
    writer = PillowWriter(fps=FPS)
    anim.save(str(ruta), writer=writer, dpi=90)
    plt.close(fig)

    return ruta
