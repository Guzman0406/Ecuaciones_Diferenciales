"""
main.py - Orquestador del proyecto. Todo el flujo mediante ventanas Tkinter.
Ejecución: cd tanque_edo/src && python main.py
"""

import os
import sys
import subprocess
import tkinter as tk
from tkinter import ttk
from pathlib import Path

# 1. Pedir parámetros al usuario (abre ventana Tkinter)
from interfaz import pedir_parametros
p = pedir_parametros()

# 2. Ejecutar todos los cálculos
from calculos import (resolver_edo, solucion_analitica, calcular_caudal,
                      escenarios_orificio, simular_consumo_hogar)

t_num, h_num          = resolver_edo(p)
t_anal                = __import__("numpy").linspace(0, p["t_vacio"], 2000)
h_anal                = solucion_analitica(p, t_anal)
escenarios            = escenarios_orificio(p)
t_consumo, _, vol_L   = simular_consumo_hogar(p)

resultados = {
    "t_num":          t_num,
    "h_num":          h_num,
    "t_anal":         t_anal,
    "h_anal":         h_anal,
    "escenarios":     escenarios,
    "t_consumo":      t_consumo,
    "volumen_litros": vol_L,
}

# 3. Generar gráficas PNG
from graficas import generar_todas
rutas_png = generar_todas(p, resultados)

# 4. Generar GIF con ventana de progreso
from animacion import generar_gif, N_FRAMES

ventana_prog = tk.Tk()
ventana_prog.title("Generando animación...")
ventana_prog.resizable(False, False)

tk.Label(ventana_prog, text="Generando animación GIF, por favor espera...").pack(pady=10)
barra = ttk.Progressbar(ventana_prog, mode="determinate", maximum=N_FRAMES, length=300)
barra.pack(padx=20, pady=6)
lbl_frame = tk.Label(ventana_prog, text="Frame 0 de 80")
lbl_frame.pack(pady=4)


def actualizar_progreso(frame_actual, total):
    barra["value"] = frame_actual
    lbl_frame.config(text=f"Frame {frame_actual} de {total}")
    ventana_prog.update()


ruta_gif = generar_gif(p, t_num, h_num, callback=actualizar_progreso)
ventana_prog.destroy()

# 5. Ventana de resumen final
todos_los_archivos = rutas_png + [ruta_gif]

ventana_res = tk.Tk()
ventana_res.title("Simulación completada")
ventana_res.resizable(False, False)

tk.Label(ventana_res, text="✓ Simulación completada",
         font=("Arial", 13, "bold"), fg="green").pack(pady=12)

tk.Label(ventana_res, text="Archivos generados:").pack(anchor="w", padx=20)

frame_lista = tk.Frame(ventana_res)
frame_lista.pack(padx=20, pady=4, fill="both")

for ruta in todos_los_archivos:
    kb = os.path.getsize(ruta) / 1024
    tk.Label(frame_lista, text=f"  {ruta.name}  —  {kb:.1f} KB",
             anchor="w").pack(fill="x")

ruta_output = Path(__file__).parent.parent / "output"


def abrir_carpeta():
    if sys.platform == "win32":
        os.startfile(str(ruta_output))
    else:
        subprocess.run(["xdg-open", str(ruta_output)])


frame_botones = tk.Frame(ventana_res)
frame_botones.pack(pady=14)

tk.Button(frame_botones, text="Abrir carpeta output",
          command=abrir_carpeta).pack(side="left", padx=10)
tk.Button(frame_botones, text="Cerrar",
          command=ventana_res.destroy).pack(side="left", padx=10)

ventana_res.mainloop()
