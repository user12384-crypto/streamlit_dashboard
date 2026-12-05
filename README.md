# Obesidad y sobrepeso en estudiantes de Nueva York (2010-2018)

Dashboard interactivo hecho con Streamlit. Es la Tarea 4 del curso **Programación para el análisis de datos (203008069)**, Universidad Nacional Abierta y a Distancia (UNAD).

## Descripción del proyecto

Este proyecto convierte un análisis exploratorio de datos en un tablero que cualquier persona puede mover y entender. Muestra cuántos estudiantes de escuelas públicas del estado de Nueva York, sin contar la ciudad de Nueva York, tienen obesidad o sobrepeso, y cómo cambia ese porcentaje según la región, el nivel escolar y el periodo.

El dataset es *Student Weight Status* (Anexo 3 del curso): porcentajes de estudiantes con sobrepeso y con obesidad por distrito escolar, en cuatro periodos entre 2010 y 2018, separados entre primaria y secundaria y media. Se usó porque trae variables categóricas (región, nivel, periodo) y numéricas (porcentajes) que permiten filtros, comparaciones y una prueba estadística clara.

El tablero no hace un análisis nuevo: comunica el mismo EDA a una audiencia no técnica, con filtros en la barra lateral, métricas, cuatro gráficos, una validación estadística explicada en lenguaje sencillo y una narrativa de hallazgos.

## Captura del dashboard

![Captura del dashboard](docs/captura_dashboard.png)

## Dashboard publicado

https://appdashboard-lsneuj3crdinnkmfzwamsa.streamlit.app/


## Hallazgos principales

- En secundaria y media hay más obesidad que en primaria: cerca de 20 de cada 100 estudiantes frente a 17 de cada 100.
- La diferencia es real según una prueba t pareada: unos 3 puntos porcentuales, en 72 de cada 100 comparaciones entre un distrito y sí mismo.
- Las regiones con más obesidad son Centro de Nueva York y Nueva York-Penn (alrededor de 20 de cada 100); las de menos, el Valle del Hudson y Nassau-Suffolk (cerca de 16 de cada 100).
- Entre 2010 y 2018 casi no hubo cambios: el promedio se mantuvo alrededor de 18 de cada 100.
- Sobrepeso y obesidad se relacionan de forma débil (r = 0,20) y los datos no permiten hablar de causas.

## Cómo ejecutarlo en tu computador

1. Instala Python 3.10 o superior.
2. Clona el repositorio y entra a la carpeta:
   ```bash
   git clone https://github.com/user12384-crypto/streamlit_dashboard
   cd streamlit_dashboard
   ```
3. Instala las librerías:
   ```bash
   pip install -r requirements.txt
   ```
4. Ejecuta la app:
   ```bash
   streamlit run app.py
   ```
5. Abre `http://localhost:8501` en tu navegador.

## Archivos

| Archivo | Para qué sirve |
|---|---|
| `app.py` | Código principal del dashboard |
| `student_weight_status.csv` | Datos |
| `requirements.txt` | Librerías necesarias |
| `.streamlit/config.toml` | Tema claro de la app |
| `docs/captura_dashboard.png` | Captura usada en este README |


