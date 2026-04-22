import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk, ImageSequence
import math, os, sys, subprocess
from pathlib import Path
import calculos, graficas, animacion

# Reproduce el GIF 
def play_gif(lbl, frames, idx=0):
    if not frames: return
    lbl.config(image=frames[idx]); lbl.after(50, play_gif, lbl, frames, (idx + 1) % len(frames))

#  ejecuta cálculos, gráficas y animación en el panel derecho
def _ejecutar_todo(root, p, p_der):
    for w in p_der.winfo_children(): w.destroy()
    p_der.configure(bg="#1e1e2e")
    tk.Label(p_der, text="✓ DASHBOARD DE RESULTADOS", font=("Segoe UI", 12, "bold"), bg="#1e1e2e", fg="#a6e3a1").pack(pady=5)
    
    # Obtener los resultados
    t_num, h_num = calculos.resolver_edo(p)
    res = {"t_num": t_num, "h_num": h_num, "t_anal": (ta := calculos.np.linspace(0, p["t_vacio"], 2000)),
           "h_anal": calculos.solucion_analitica(p, ta), "escenarios": calculos.escenarios_orificio(p), 
           "t_consumo": (c := calculos.simular_consumo_hogar(p))[0], "volumen_litros": c[2]}

    # Generar archivos de salida
    rutas = graficas.generar_todas(p, res)
    ruta_gif = animacion.generar_gif(p, t_num, h_num, callback=lambda f, t: root.update())
    
    # Contenedor de visualización (GIF + Gráficas)
    viz = tk.Frame(p_der, bg="#1e1e2e"); viz.pack(pady=2, fill="both", expand=True)
    root.frames = []
    
    # Cargar y reproducir GIF
    gif_img = Image.open(ruta_gif)
    root.gif_frames = [ImageTk.PhotoImage(f.copy().convert("RGBA").resize((180, 270))) for f in ImageSequence.Iterator(gif_img)]
    l_gif = tk.Label(viz, bg="#1e1e2e", bd=0); l_gif.pack(side="left", padx=10)
    play_gif(l_gif, root.gif_frames)

    # Cuadrícula para las gráficas
    g_grid = tk.Frame(viz, bg="#1e1e2e"); g_grid.pack(side="left", padx=5)
    for i, r in enumerate(rutas[:4]):
        img = ImageTk.PhotoImage(Image.open(r).resize((280, 200)))
        root.frames.append(img)
        tk.Label(g_grid, image=img, bg="#1e1e2e", bd=1, relief="solid").grid(row=i//2, column=i%2, padx=2, pady=2)

    # Botón para explorar los archivos generados
    tk.Button(p_der, text="ABRIR CARPETA DE SALIDA", font=("Segoe UI", 9, "bold"), bg="#89b4fa", fg="#1e1e2e", 
              relief="flat", padx=30, pady=8, command=lambda: os.startfile(str(Path(__file__).parent.parent / "output"))).pack(pady=5)

# Valida las entradas y
def _presionar_ejecutar(root, vars, p_der, lbl_v):
    try:
        nom = {"d_tanque": "Tanque", "d_orificio": "Orificio", "h0": "Altura h0", "cd": "cd", 
               "g": "Gravedad", "personas": "Personas", "consumo_dia": "Consumo", "litros_tanque": "Capacidad"}
        try:
            p = {k: (int(v.get()) if k=="personas" else float(v.get())) for k,v in vars.items()}
        except ValueError: raise ValueError("Por favor, ingresa solo números.")
        
        # Validaciones de rango y lógica física
        for k, v in p.items():
            if v <= 0: raise ValueError(f"'{nom[k]}' debe ser > 0")
        if p["cd"] > 1: raise ValueError("cd debe ser entre 0.1 y 1.0")
        if p["d_orificio"] >= p["d_tanque"]: raise ValueError("Orificio debe ser menor al Tanque.")
        
        # Cálculo de constantes hidráulicas iniciales
        at, ao = math.pi*(p["d_tanque"]/2)**2, math.pi*(p["d_orificio"]/2)**2
        k = (p["cd"]*ao/at)*math.sqrt(2*p["g"])
        p.update({"AT": at, "Ao": ao, "k": k, "t_vacio": 2*math.sqrt(p["h0"])/k})
        root.geometry("1380x680")
        lbl_v.config(text="✓ Parámetros listos", fg="#a6e3a1")
        _ejecutar_todo(root, p, p_der)
    except Exception as e: 
        lbl_v.config(text="✗ Error en datos", fg="#f38ba8")
        messagebox.showerror("Error", str(e))

# ventana de problemática y glosario
def mostrar_ayuda():
    prob = ("PROBLEMÁTICA:\nEn México el agua es intermitente en muchas regiones. Los hogares dependen de tinacos "
            "para almacenar agua. El problema es: ¿cuánto tarda un tinaco en vaciarse por gravedad? "
            "¿Y cuánto dura el suministro si una familia consume agua al mismo tiempo?\n\n")
    glos = ("GLOSARIO DE ENTRADAS:\n"
            "• Diámetro Tanque: Ancho del depósito cilíndrico (> 0).\n"
            "• Diámetro Orificio: Diámetro de la tubería de salida (> 0 y < tanque).\n"
            "• Altura inicial h0: Nivel de agua al iniciar la simulación (> 0).\n"
            "• Coef. cd: Factor de forma y fricción (rango 0.1 a 1.0).\n"
            "• Personas: Número de integrantes que habitan el hogar (≥ 1).\n"
            "• Consumo p/d: Litros de agua promedio usados por persona al día (> 0).\n"
            "• Capacidad: Volumen total de almacenamiento del tinaco en litros (> 0).")
    messagebox.showinfo("Problemática & Glosario", prob + glos)

# ventana principal y los paneles de control
def iniciar_dashboard():
    root = tk.Tk(); root.title("Tinaco Sim Dashboard (Ley de Torricelli)")
    root.geometry("640x680"); root.configure(bg="#1e1e2e"); root.resizable(False, False)

    p_izq = tk.Frame(root, bg="#1e1e2e", width=580, height=680); p_izq.pack(side="left", fill="both")
    p_izq.pack_propagate(0)
    p_der = tk.Frame(root, bg="#1e1e2e", width=800, height=680); p_der.pack(side="left", fill="both")
    p_der.pack_propagate(0)

    # Botón de información superior
    top = tk.Frame(p_izq, bg="#1e1e2e"); top.pack(fill="x", padx=20, pady=5)
    tk.Button(top, text="ℹ Info & Glosario", font=("Segoe UI", 8), bg="#313244", fg="#89b4fa", 
              relief="flat", command=mostrar_ayuda).pack(side="right")

    tk.Label(p_izq, text="CONFIGURACIÓN DEL SISTEMA", font=("Segoe UI", 15, "bold"), bg="#1e1e2e", fg="#89b4fa").pack(pady=5)
    
    # tarjetas agrupadoras de inputs
    def crear_card(parent, titulo, campos, vars):
        f = tk.LabelFrame(parent, text=titulo, font=("Segoe UI", 10, "bold"), bg="#313244", fg="#cdd6f4", padx=15, pady=10, relief="flat", bd=0)
        f.pack(side="top", pady=5, fill="x", padx=30)
        for et, cl, df, h in campos:
            r = tk.Frame(f, bg="#313244", pady=4); r.pack(fill="x")
            tk.Label(r, text=et, font=("Segoe UI", 9), bg="#313244", fg="#cdd6f4", width=18, anchor="w").pack(side="left")
            v = tk.StringVar(value=df); vars[cl] = v
            e = tk.Entry(r, textvariable=v, font=("Segoe UI", 9, "bold"), width=7, bg="#1e1e2e", fg="white", relief="flat", justify="center")
            if cl == "g": e.config(state="readonly", readonlybackground="#1e1e2e", fg="#a6e3a1")
            e.pack(side="left", padx=5)
            tk.Label(r, text=h, font=("Segoe UI", 8, "italic"), bg="#313244", fg="#9399b2", width=12, anchor="w").pack(side="left")

    vars = {}
    crear_card(p_izq, "1. Datos Físicos", [
        ("Diámetro tanque:", "d_tanque", "1.10", "> 0"), ("Diámetro orificio:", "d_orificio", "0.019", "< Tanque"),
        ("Altura inicial h0:", "h0", "1.20", "> 0"), ("Coef. descarga cd:", "cd", "0.62", "0.1 a 1.0"), ("Gravedad g:", "g", "9.81", "9.81 m/s²")
    ], vars)
    crear_card(p_izq, "2. Consumo Doméstico", [
        ("Personas:", "personas", "4", "≥ 1"), ("Consumo p/d:", "consumo_dia", "150", "> 0"), ("Capacidad:", "litros_tanque", "1100", "> 0")
    ], vars)

    # Cálculo dinámico de k y tiempo estimado en tiempo real
    lbl_r = tk.Label(p_izq, text="k = --- | t_vaciado ≈ --- min", font=("Consolas", 14, "bold"), bg="#1e1e2e", fg="#a6e3a1")
    lbl_r.pack(pady=10)
    def upd(*a):
        try:
            at, ao = math.pi*(float(vars["d_tanque"].get())/2)**2, math.pi*(float(vars["d_orificio"].get())/2)**2
            k = (float(vars["cd"].get())*ao/at)*math.sqrt(2*float(vars["g"].get()))
            tv = (2*math.sqrt(float(vars["h0"].get()))/k)/60
            lbl_r.config(text=f"k = {k:.6f} | t_vaciado ≈ {tv:.2f} min")
        except: lbl_r.config(text="k = --- | t_vaciado ≈ --- min")
    for v in vars.values(): v.trace_add("write", upd); upd()

    # Botón principal de ejecución
    lbl_v = tk.Label(p_izq, text="Configuración pendiente", font=("Segoe UI", 9), bg="#1e1e2e", fg="#9399b2")
    tk.Button(p_izq, text="Ejecutar Simulación", font=("Segoe UI", 12, "bold"), bg="#89b4fa", fg="#1e1e2e", relief="flat", cursor="hand2", padx=50, pady=12, command=lambda: _presionar_ejecutar(root, vars, p_der, lbl_v)).pack(pady=5)
    lbl_v.pack()
    root.geometry(f"+{(root.winfo_screenwidth()//2)-320}+{(root.winfo_screenheight()//2)-340}"); root.mainloop()

if __name__ == "__main__": iniciar_dashboard()
