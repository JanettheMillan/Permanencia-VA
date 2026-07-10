# Sistema de Análisis de Permanencia UTEZ

Aplicación de escritorio en Python con interfaz gráfica para analizar video en tiempo real o archivos locales, detectar personas y estimar su tiempo de permanencia mediante YOLOv8 y DeepSORT. Está orientada a escenarios como control de aforo, monitoreo de presencia y generación de reportes de permanencia.

## Qué hace el proyecto

- Carga videos locales en formatos compatibles o ejecuta análisis en vivo desde la cámara.
- Detecta personas en cada cuadro usando un modelo YOLOv8.
- Asigna seguimiento a cada persona con DeepSORT para mantener una identidad temporal consistente.
- Calcula hora de entrada, hora de salida y duración de permanencia por persona.
- Exporta el resultado a CSV y permite convertirlo a Excel desde la interfaz.
- Muestra la videoalimentación procesada en una ventana PyQt5 con controles de inicio, detención y exportación.

## Tecnologías utilizadas

- Python 3.x
- PyQt5
- OpenCV
- Ultralytics YOLOv8
- deep_sort_realtime
- pandas

## Requisitos previos

- Python 3.10 o superior recomendado.
- `pip` actualizado.
- Cámara web si vas a usar el modo en vivo.
- El archivo `yolov8n.pt` debe estar presente en la raíz del proyecto.

## Instalación y ejecución

1. Clona el repositorio y entra en la carpeta del proyecto.
2. Crea y activa un entorno virtual.

```bash
python -m venv .venv
.venv\Scripts\activate
```

3. Instala las dependencias.

```bash
pip install -r requirements.txt
```

4. Ejecuta la aplicación.

```bash
python main.py
```

### Uso

- **Cargar video**: selecciona un archivo local para analizarlo.
- **Análisis en vivo**: inicia el análisis desde la cámara.
- **Detener análisis**: detiene la captura activa.
- **Descargar Excel**: exporta el CSV generado a `.xlsx`.

## Estructura del proyecto

```text
.
├── main.py              # Punto de entrada de la aplicación
├── analysis.py          # Hilo de análisis de video, detección y exportación CSV
├── ui.py                # Ventana principal y controles de la interfaz
├── camara.png           # Imagen usada como placeholder en la interfaz
├── yolov8n.pt           # Pesos del modelo YOLOv8 utilizados por la app
├── requirements.txt     # Dependencias del proyecto
├── reporte_final.csv    # Salida generada por el análisis
├── reportes.xlsx        # Archivo de salida/ejemplo para Excel
├── .venv/               # Entorno virtual local (no se debe versionar)
└── env/                 # Segundo entorno virtual local (no se debe versionar)
```

## Notas de organización recomendada

- Mantén un solo entorno virtual en la raíz, preferentemente `.venv`, y elimina el duplicado `env/` si ya no se usa.
- Separa en el futuro la lógica de análisis, la interfaz y la exportación de reportes para que el proyecto escale mejor.
- Los archivos `reporte_final.csv` y `reportes.xlsx` son salidas generadas; si no quieres versionarlos, déjalos fuera de Git.

## Seguridad y archivos sensibles

- No se encontraron claves, tokens ni contraseñas hardcodeadas en el código del proyecto.
- Aun así, conviene revisar antes de publicar que no se suban archivos de entorno, reportes generados o modelos pesados no necesarios.

## Autor

Janetthe Millán Millán - 