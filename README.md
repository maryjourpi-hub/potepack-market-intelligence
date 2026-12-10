# PotePack Market Intelligence
Proyecto 03 del portafolio de Cálculo Actuarial: inteligencia de mercados para pequeñas marcas mexicanas de cosmética. Aplicación local independiente de los proyectos 01 y 02. Analiza oferta pública y simula decisiones; no predice ventas observadas.

## Instalación (Windows PowerShell, Python 3.13 recomendado)
Desde la raíz de la carpeta extraída:
```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py --server.address 127.0.0.1
```
En Linux/macOS usar `python3 -m venv .venv` y `.venv/bin/python` en los demás comandos. Abrir la URL local indicada. No se requieren claves ni otros repositorios. `python -m src.report` regenera el resumen CSV con los datos originales (usar el Python del entorno virtual).

## Datos y privacidad
`data/mercado.csv` conserva 107 observaciones exploratorias con URL y fecha (9-12-2026), recopiladas en etapas anteriores. No todas se verificaron individualmente ni son comparables. `data/catalogo.csv` contiene exclusivamente referencias y precios sintéticos. Los demás CSV son plantillas o directorio público. La base SQLite se crea en `local/`, separada por modo; el modo empresarial comienza sin ventas ni campañas y carga el catálogo privado únicamente si se proporciona `privado/catalogo.csv` antes de la primera ejecución. Ambos modos incorporan las observaciones públicas. No publiques `local/`, `privado/`, respaldos ni expedientes internos. La versión privada contiene activos y catálogo documentados, no stock actual. No hay sincronización con Shopify.

## Documentación
- [Marco teórico y metodología](docs/Marco_teorico.md)
- [Manual](docs/Manual.md)
- [Diccionario](docs/Diccionario.md)
- [Resultados reproducibles](results/calidad.csv)

## Limitaciones y autoría
Prototipo académico para uso local. No es una encuesta probabilística ni mide cuotas de mercado. No hay histórico de campañas ni validación predictiva. La estudiante define el problema y revisa los supuestos, datos y resultados; se utilizó asistencia de IA para investigación, programación y documentación. Revisar y defender el contenido antes de entregar. No se otorgan permisos sobre activos de terceros.
