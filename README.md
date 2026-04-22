# Modelado y Simulación del Vaciado de un Tanque
## Proyecto EDO — Universidad Politécnica de Chiapas

### Estructura del proyecto
```
tanque_edo/
├── src/
│   ├── config.py              # Parámetros físicos del sistema
│   ├── modelo.py              # EDO + solución numérica y analítica
│   ├── graficas.py            # Visualizaciones estáticas
│   ├── animacion.py           # Animación GIF
│   ├── modelo_predictivo.py   # Modelo de consumo doméstico
│   └── main.py                # Punto de entrada principal
├── output/
│   ├── graficas/              # PNGs generados
│   └── gif/                   # Animación GIF
├── latex/
│   └── reporte.tex            # Reporte técnico en LaTeX
├── requirements.txt
└── README.md
```

### Instalación y ejecución
```bash
pip install -r requirements.txt
cd src
python main.py          # Ejecución completa (incluye GIF)
python main.py --no-gif # Sin animación (más rápido)
```

### Tecnologías
- Python 3.10+
- numpy, scipy, matplotlib, Pillow
- Método numérico: Runge-Kutta 45 (RK45)
