# 🌎 Sismos significativos en el mundo, 1965-2016: dashboard interactivo

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](PEGAR_AQUI_URL_DE_STREAMLIT)

**Dashboard publicado:** https://sismos-eyder.streamlit.app/

## Descripción del proyecto

Este proyecto convierte el análisis exploratorio de datos (EDA) de la Tarea 3 en un tablero interactivo pensado para personas sin formación en estadística, como directivos o equipos de gestión del riesgo. No es un análisis nuevo: usa los mismos datos, la misma limpieza, las mismas clases de profundidad y magnitud, los gráficos y la prueba estadística de la Tarea 3, pero los presenta con filtros y explicaciones en lenguaje sencillo.

El conjunto de datos es *Significant Earthquakes, 1965-2016*, publicado por el Servicio Geológico de Estados Unidos (USGS) en Kaggle. Reúne 23.412 eventos de magnitud 5,5 o mayor ocurridos en todo el mundo: el 99 % son sismos y el resto, explosiones (casi todas pruebas nucleares). De cada evento trae la fecha, la ubicación, la profundidad en km, la magnitud y si el dato fue revisado por un analista.

Elegí este dataset porque Colombia está en el borde noroccidental de Sudamérica, donde la placa de Nazca se hunde bajo la Suramericana, y la mayor parte de su población vive en zonas de amenaza sísmica intermedia o alta. Entender cómo se distribuyen los sismos fuertes según su magnitud, profundidad, lugar y año, y separar lo que es fenómeno real de lo que es efecto de la forma de medir, sirve a la ingeniería y a la gestión del riesgo.

## Captura del dashboard

<img width="916" height="477" alt="image" src="https://github.com/user-attachments/assets/fd0fe6c8-f172-4b3c-8640-db6da50d129f" />

## Hallazgos principales

1. **La mayoría de los sismos son moderados:** el 68,6 % tiene magnitud entre 5,5 y 5,9. Solo 738 eventos (3,2 %) alcanzaron magnitud 7 o más, unos 14 por año, y 40 llegaron a 8 o más.
2. **El 79,9 % ocurre cerca de la superficie,** a menos de 70 km de profundidad. La profundidad no anticipa la fuerza: correlación prácticamente nula (r = 0,02) y la misma magnitud típica (mediana de 5,8) en sismos superficiales y profundos.
3. **Los registros automáticos parecían más fuertes, pero era un efecto de la época:** la prueba t de Welch muestra una diferencia significativa entre *Automatic* (6,01) y *Reviewed* (5,87) (t = 15,28, p ≈ 6 × 10⁻⁵¹, d = 0,33). Sin embargo, el 97 % de los automáticos son de 1965–1975 y desde 1980 la diferencia desaparece (p = 0,516).
4. **El número de eventos registrados crece unos 4,3 por año** (de 234 en 1966 a 713 en 2011, año de las réplicas de Tōhoku), mientras la magnitud media baja levemente. Esto es coherente con una mejor detección y no con un aumento real de la actividad sísmica.
5. **En Colombia hubo 190 eventos** (122 superficiales, 67 intermedios y 1 profundo, de M 8,0 en 1970 a 645 km). Se identifica el nido sísmico de Bucaramanga, a unos 160 km de profundidad.

## Estructura del repositorio

```
├── app.py              # Código del dashboard en Streamlit
├── database.csv        # Dataset (USGS, 2,3 MB)
├── requirements.txt    # Librerías necesarias
├── captura_dashboard.png
└── README.md
```

## Instalación y ejecución local

1. Instala Python 3.10 o superior.
2. Clona el repositorio:
   ```bash
   git clone PEGAR_AQUI_URL_DEL_REPOSITORIO
   cd NOMBRE_DEL_REPOSITORIO
   ```
3. (Opcional) Crea y activa un entorno virtual:
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS / Linux
   source venv/bin/activate
   ```
4. Instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```
5. Ejecuta el dashboard:
   ```bash
   streamlit run app.py
   ```
6. Abre http://localhost:8501 en el navegador.

## Fuente de datos

U.S. Geological Survey. (2017). *Significant Earthquakes, 1965-2016* [Conjunto de datos]. Kaggle. https://www.kaggle.com/datasets/usgs/earthquake-database

## Autor

- **Estudiante:** Eyder Viveros Rodriguez
- **Grupo:** 25
- **Curso:** Programación para el análisis de datos (203008069)
- **Universidad:** Universidad Nacional Abierta y a Distancia (UNAD)
- **Fecha:** diciembre de 2026
