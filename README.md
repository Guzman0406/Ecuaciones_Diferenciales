# Simulación de Vaciado de Tinaco — EDO y Ley de Torricelli

Proyecto universitario que modela el vaciado gravitacional de un tinaco doméstico usando
la EDO `dh/dt = -k·√h` (Ley de Torricelli), resuelta analítica y numéricamente con RK45.
Incluye interfaz gráfica Tkinter, 4 gráficas PNG, animación GIF y modelo de consumo doméstico.

## Estructura de carpetas

```
tanque_edo/
├── src/
│   ├── interfaz.py        ← ventana Tkinter de parámetros
│   ├── calculos.py        ← matemática y resolución numérica
│   ├── graficas.py        ← 4 gráficas PNG
│   ├── animacion.py       ← animación GIF
│   └── main.py            ← orquestador principal
├── output/
│   ├── graficas/          ← se crea automáticamente
│   └── gif/               ← se crea automáticamente
├── latex/
│   └── reporte.tex
├── requirements.txt
└── README.md
```

## Instalación

```bash
pip install -r requirements.txt
```

## Ejecución

```bash
cd src
python main.py
```

## Archivos que genera automáticamente

| Archivo | Descripción |
|---|---|
| `output/graficas/altura_vs_tiempo.png` | Numérica vs analítica |
| `output/graficas/caudal_vs_tiempo.png` | Q(t) en L/min |
| `output/graficas/escenarios.png` | 3 diámetros de orificio |
| `output/graficas/consumo_hogar.png` | Volumen con consumo doméstico |
| `output/gif/vaciado_tanque.gif` | Animación 80 frames |

## Compilar reporte LaTeX

```bash
cd latex
pdflatex reporte.tex
pdflatex reporte.tex
```
