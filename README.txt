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
