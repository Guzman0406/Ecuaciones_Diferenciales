"""
interfaz.py - Ventana para ingresar los parámetros del tinaco.
El usuario llena los campos y presiona Ejecutar.
"""

import tkinter as tk
from tkinter import messagebox
import math

# Variable global para guardar los resultados cuando el usuario presione Ejecutar
_parametros = {}
_ejecutar_ok = False


def _calcular_info(vars_dict, lbl_info):
    """Recalcula k y t_vaciado en tiempo real y actualiza el label."""
    try:
        d_tanque   = float(vars_dict["d_tanque"].get())
        d_orificio = float(vars_dict["d_orificio"].get())
        h0         = float(vars_dict["h0"].get())
        cd         = float(vars_dict["cd"].get())
        g          = float(vars_dict["g"].get())

        AT = math.pi * (d_tanque / 2) ** 2
        Ao = math.pi * (d_orificio / 2) ** 2
        k  = (cd * Ao / AT) * math.sqrt(2 * g)
        t_vacio_min = (2 * math.sqrt(h0) / k) / 60

        lbl_info.config(text=f"k = {k:.6f} | t_vaciado ≈ {t_vacio_min:.2f} min")
    except (ValueError, ZeroDivisionError):
        lbl_info.config(text="k = --- | t_vaciado ≈ --- min")


def _presionar_ejecutar(root, vars_dict):
    """Valida los campos y cierra la ventana si todo está bien."""
    global _parametros, _ejecutar_ok

    # Leer valores
    try:
        d_tanque   = float(vars_dict["d_tanque"].get())
        d_orificio = float(vars_dict["d_orificio"].get())
        h0         = float(vars_dict["h0"].get())
        cd         = float(vars_dict["cd"].get())
        g          = float(vars_dict["g"].get())
        personas   = int(vars_dict["personas"].get())
        consumo    = float(vars_dict["consumo"].get())
        litros     = float(vars_dict["litros"].get())
    except ValueError:
        messagebox.showerror("Error", "Todos los campos deben ser números válidos.")
        return

    # Validaciones
    if any(v <= 0 for v in [d_tanque, d_orificio, h0, g, personas, consumo, litros]):
        messagebox.showerror("Error", "Todos los valores deben ser positivos.")
        return
    if cd <= 0 or cd > 1.0:
        messagebox.showerror("Error", "El coeficiente cd debe estar entre 0 y 1.")
        return
    if d_orificio >= d_tanque:
        messagebox.showerror("Error", "El diámetro del orificio debe ser menor al del tanque.")
        return

    # Calcular áreas y constantes
    AT = math.pi * (d_tanque / 2) ** 2
    Ao = math.pi * (d_orificio / 2) ** 2
    k  = (cd * Ao / AT) * math.sqrt(2 * g)
    t_vacio = 2 * math.sqrt(h0) / k

    _parametros = {
        "AT": AT,
        "Ao": Ao,
        "h0": h0,
        "k": k,
        "g": g,
        "cd": cd,
        "t_vacio": t_vacio,
        "personas": personas,
        "consumo_dia": consumo,
        "litros_tanque": litros
    }
    _ejecutar_ok = True
    root.destroy()


def pedir_parametros():
    """Muestra la ventana de parámetros y retorna el diccionario con los valores."""
    root = tk.Tk()
    root.title("Simulación de Vaciado de Tinaco")
    root.resizable(False, False)

    # Definición de campos: (etiqueta, clave, valor_default, unidad)
    campos = [
        ("Diámetro del tanque",        "d_tanque",   "1.10",  "m"),
        ("Diámetro del orificio",       "d_orificio", "0.019", "m"),
        ("Altura inicial h0",           "h0",         "1.20",  "m"),
        ("Coeficiente de descarga cd",  "cd",         "0.62",  "-"),
        ("Gravedad g",                  "g",          "9.81",  "m/s²"),
        ("Número de personas",          "personas",   "4",     "-"),
        ("Consumo por persona/día",     "consumo",    "150",   "L/día"),
        ("Capacidad total del tinaco",  "litros",     "1100",  "L"),
    ]

    vars_dict = {}

    for i, (etiqueta, clave, default, unidad) in enumerate(campos):
        tk.Label(root, text=etiqueta).grid(row=i, column=0, sticky="w", padx=10, pady=4)
        var = tk.StringVar(value=default)
        vars_dict[clave] = var
        tk.Entry(root, textvariable=var, width=12).grid(row=i, column=1, padx=6, pady=4)
        tk.Label(root, text=unidad).grid(row=i, column=2, sticky="w", padx=4)

    # Label de información en tiempo real
    lbl_info = tk.Label(root, text="k = --- | t_vaciado ≈ --- min", fg="blue")
    lbl_info.grid(row=len(campos), column=0, columnspan=3, pady=6)

    # Conectar trazas para actualización en tiempo real
    for var in vars_dict.values():
        var.trace_add("write", lambda *_: _calcular_info(vars_dict, lbl_info))

    tk.Button(
        root, text="Ejecutar Simulación",
        command=lambda: _presionar_ejecutar(root, vars_dict)
    ).grid(row=len(campos)+1, column=0, columnspan=3, pady=10)

    root.mainloop()

    if not _ejecutar_ok:
        raise SystemExit("Simulación cancelada.")

    return _parametros
