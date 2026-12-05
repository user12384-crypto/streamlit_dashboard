
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from scipy import stats

st.set_page_config(
    page_title="Peso estudiantil en Nueva York",
    page_icon=None,
    layout="wide",
)


INK = "#191919"        # texto principal
MUTED = "#666666"      # texto secundario
GRID = "#e5e5e5"       # rejilla y ejes recesivos
AZUL = "#257de0"       # serie 1: Primaria
NARANJA = "#f47230"    # serie 2: Secundaria y media

NIVELES = {"ELEMENTARY": "Primaria", "MIDDLE/HIGH": "Secundaria y media"}
ORDEN_NIVELES = ["Primaria", "Secundaria y media"]
COLOR_NIVEL = {"Primaria": AZUL, "Secundaria y media": NARANJA}
MARCADOR = {"Primaria": "o", "Secundaria y media": "^"}

REGIONES = {
    "CENTRAL NEW YORK": "Centro de Nueva York",
    "FINGER LAKES": "Finger Lakes",
    "HUDSON VALLEY": "Valle del Hudson",
    "NASSAU-SUFFOLK": "Nassau-Suffolk",
    "NEW YORK - PENN": "Nueva York-Penn",
    "NORTHEASTERN NEW YORK": "Noreste de Nueva York",
    "WESTERN NEW YORK": "Oeste de Nueva York",
}

# ----------------------------------------------------------------------------
@st.cache_data
def cargar_datos() -> pd.DataFrame:
    ruta = Path(__file__).parent / "student_weight_status.csv"
    df = pd.read_csv(ruta)

    
    df = df[(df["AREA TYPE"] == "SCHOOL DISTRICT") & (df["GRADE LEVEL"].isin(NIVELES))]
    df = df.dropna(subset=["PCT OBESE", "PCT OVERWEIGHT"])
    df = df.drop_duplicates(subset=["AREA NAME", "SCHOOL YEARS", "GRADE LEVEL"])

    df = df.assign(
        distrito=df["AREA NAME"].str.title(),
        condado=df["COUNTY"].str.title(),
        region=df["REGION"].map(REGIONES),
        periodo=df["SCHOOL YEARS"],
        nivel=df["GRADE LEVEL"].map(NIVELES),
        pct_obesidad=df["PCT OBESE"],
        pct_sobrepeso=df["PCT OVERWEIGHT"],
        n_obesidad=df["NO. OBESE"],
        n_sobrepeso=df["NO. OVERWEIGHT"],
    )
    columnas = ["distrito", "condado", "region", "periodo", "nivel",
                "pct_obesidad", "pct_sobrepeso", "n_obesidad", "n_sobrepeso"]
    return df[columnas].dropna(subset=["region"]).reset_index(drop=True)


@st.cache_data
def prueba_por_nivel(df: pd.DataFrame) -> dict:
    """Compara obesidad entre niveles. Cada distrito se compara consigo mismo
    en el mismo periodo (prueba t pareada)."""
    piv = df.pivot_table(index=["distrito", "periodo"], columns="nivel",
                         values="pct_obesidad").dropna()
    sec, pri = piv["Secundaria y media"], piv["Primaria"]
    t, p = stats.ttest_rel(sec, pri)
    welch = stats.ttest_ind(
        df.loc[df["nivel"] == "Secundaria y media", "pct_obesidad"],
        df.loc[df["nivel"] == "Primaria", "pct_obesidad"],
        equal_var=False,
    )
    return {
        "pares": len(piv),
        "diferencia": float((sec - pri).mean()),
        "pct_mayor": float((sec > pri).mean() * 100),
        "t": float(t),
        "p": float(p),
        "gl": len(piv) - 1,
        "welch_t": float(welch.statistic),
        "welch_p": float(welch.pvalue),
    }


# ----------------------------------------------------------------------------
def estilo(ax, titulo, xlabel, ylabel, grid_axis="y"):
    ax.set_title(titulo, loc="left", fontsize=12, fontweight="bold", color=INK, pad=12)
    ax.set_xlabel(xlabel, color=MUTED, fontsize=10)
    ax.set_ylabel(ylabel, color=MUTED, fontsize=10)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=9, length=0)
    ax.grid(axis=grid_axis, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def mostrar(fig, alt=""):
    st.pyplot(fig, clear_figure=True, width="stretch", alt=alt or None)
    plt.close(fig)


def grafico_distribucion(d):
    fig, ax = plt.subplots(figsize=(6.2, 3.8))
    tope = max(float(d["pct_obesidad"].max()), 1.0)
    bins = np.linspace(0, tope, 26)
    niveles = [n for n in ORDEN_NIVELES if (d["nivel"] == n).any()]
    for n in niveles:
        ax.hist(d.loc[d["nivel"] == n, "pct_obesidad"], bins=bins, alpha=0.65,
                color=COLOR_NIVEL[n], edgecolor="white", linewidth=0.6, label=n)
    estilo(ax, "¿Qué tan común es la obesidad en los distritos?",
           "Estudiantes con obesidad (de cada 100)", "Cantidad de registros")
    if len(niveles) > 1:
        ax.legend(frameon=False, fontsize=9, labelcolor=INK)
    fig.tight_layout()
    return fig


def grafico_regiones(d, titulo="¿Dónde hay más obesidad?"):
    prom = d.groupby("region")["pct_obesidad"].mean().sort_values()
    fig, ax = plt.subplots(figsize=(6.2, 3.8))
    barras = ax.barh(prom.index, prom.values, color=AZUL, height=0.62)
    for b, v in zip(barras, prom.values):
        ax.text(v + 0.3, b.get_y() + b.get_height() / 2, f"{v:.1f}",
                va="center", fontsize=9, color=INK)
    estilo(ax, titulo, "Estudiantes con obesidad (de cada 100, promedio)", "",
           grid_axis="x")
    ax.set_xlim(0, max(prom.max() * 1.15, 1))
    fig.tight_layout()
    return fig


def grafico_tendencia(d):
    periodos = sorted(d["periodo"].unique())
    fig, ax = plt.subplots(figsize=(6.2, 3.8))
    niveles = [n for n in ORDEN_NIVELES if (d["nivel"] == n).any()]
    for n in niveles:
        serie = (d[d["nivel"] == n].groupby("periodo")["pct_obesidad"]
                 .mean().reindex(periodos))
        ax.plot(periodos, serie.values, color=COLOR_NIVEL[n], linewidth=2,
                marker="o", markersize=7, markeredgecolor="white",
                markeredgewidth=1.5, label=n)
        ultimo = serie.dropna()
        if len(ultimo):
            ax.annotate(n, (ultimo.index[-1], ultimo.iloc[-1]), xytext=(10, 0),
                        textcoords="offset points", va="center", fontsize=9,
                        color=INK)
    estilo(ax, "¿Cambió la obesidad con los años?", "Periodo escolar",
           "Estudiantes con obesidad (de cada 100)")
    ax.set_ylim(0, 25)
    ax.margins(x=0.28)
    if len(niveles) > 1:
        ax.legend(frameon=False, fontsize=9, labelcolor=INK, loc="lower left")
    fig.tight_layout()
    return fig


def grafico_dispersion(d):
    fig, ax = plt.subplots(figsize=(6.2, 3.8))
    niveles = [n for n in ORDEN_NIVELES if (d["nivel"] == n).any()]
    for n in niveles:
        sub = d[d["nivel"] == n]
        ax.scatter(sub["pct_sobrepeso"], sub["pct_obesidad"], s=11, alpha=0.3,
                   marker=MARCADOR[n], color=COLOR_NIVEL[n], edgecolors="none",
                   label=n)
    estilo(ax, "¿Más sobrepeso significa más obesidad?",
           "Estudiantes con sobrepeso (de cada 100)",
           "Estudiantes con obesidad (de cada 100)", grid_axis="both")
    if len(niveles) > 1:
        ax.legend(frameon=False, fontsize=9, labelcolor=INK, markerscale=2.2)
    fig.tight_layout()
    return fig


def grafico_niveles(d):
    prom = d.groupby("nivel")["pct_obesidad"].mean().reindex(ORDEN_NIVELES)
    fig, ax = plt.subplots(figsize=(6.2, 3.4))
    barras = ax.bar(prom.index, prom.values,
                    color=[COLOR_NIVEL[n] for n in prom.index], width=0.45)
    for b, v in zip(barras, prom.values):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.5, f"{v:.1f}",
                ha="center", fontsize=10, color=INK)
    estilo(ax, "De cada 100 estudiantes, ¿cuántos tienen obesidad?", "",
           "Estudiantes con obesidad (promedio)")
    ax.set_ylim(0, max(prom.max() * 1.25, 1))
    ax.tick_params(axis="x", labelsize=10, colors=INK)
    fig.tight_layout()
    return fig

# ----------------------------------------------------------------------------
datos = cargar_datos()
prueba = prueba_por_nivel(datos)

st.title("Obesidad y sobrepeso en estudiantes de Nueva York, 2010-2018")
st.caption(
    "Datos de distritos escolares públicos del estado de Nueva York "
    "(sin la ciudad de Nueva York), tomados de la base Student Weight Status."
)

with st.sidebar:
    st.header("Filtros")
    st.write("Mueve los controles y todo el tablero se actualiza.")
    regiones_op = sorted(datos["region"].unique())
    regiones_sel = st.multiselect("Región del estado", regiones_op, default=regiones_op)
    niveles_sel = st.multiselect("Nivel escolar", ORDEN_NIVELES, default=ORDEN_NIVELES)
    periodos_op = sorted(datos["periodo"].unique())
    periodos_sel = st.multiselect("Periodo escolar", periodos_op, default=periodos_op)
    tope = float(np.ceil(datos["pct_obesidad"].max()))
    rango = st.slider("Estudiantes con obesidad (de cada 100)", 0.0, tope,
                      (0.0, tope), step=0.5)

filtrado = datos[
    datos["region"].isin(regiones_sel)
    & datos["nivel"].isin(niveles_sel)
    & datos["periodo"].isin(periodos_sel)
    & datos["pct_obesidad"].between(rango[0], rango[1])
]

if filtrado.empty:
    st.warning("Con estos filtros no queda ningún registro. Amplía la selección "
               "en la barra lateral.")
    st.stop()

# ----------------------------------------------------------------------------
st.header("Exploración de datos")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Registros", f"{len(filtrado):,}".replace(",", "."),
          help="Cada registro es un distrito, un nivel escolar y un periodo.")
c2.metric("Obesidad (media)", f"{filtrado['pct_obesidad'].mean():.1f} %",
          help="Promedio del porcentaje de estudiantes con obesidad.")
c3.metric("Desviación estándar",
          f"{filtrado['pct_obesidad'].std():.1f} puntos",
          help="Qué tanto se alejan los registros del promedio, en puntos porcentuales. "
               "Más puntos, más diferencias entre distritos.")
c4.metric("Sobrepeso (media)", f"{filtrado['pct_sobrepeso'].mean():.1f} %",
          help="Promedio del porcentaje de estudiantes con sobrepeso.")

tabla = filtrado.drop(columns=["condado"]).rename(columns={
    "distrito": "Distrito", "region": "Región",
    "periodo": "Periodo", "nivel": "Nivel",
    "pct_obesidad": "% con obesidad", "pct_sobrepeso": "% con sobrepeso",
    "n_obesidad": "Estudiantes con obesidad",
    "n_sobrepeso": "Estudiantes con sobrepeso",
})
st.dataframe(tabla, width="stretch", hide_index=True, height=300)
st.download_button("Descargar estos registros (CSV)",
                   tabla.to_csv(index=False).encode("utf-8"),
                   file_name="registros_filtrados.csv", mime="text/csv")

# ----------------------------------------------------------------------------
st.header("Visualizaciones")
col_a, col_b = st.columns(2)
with col_a:
    mostrar(grafico_distribucion(filtrado),
            "Histograma del porcentaje de estudiantes con obesidad, por nivel escolar")
with col_b:
    mostrar(grafico_regiones(filtrado),
            "Barras con el porcentaje promedio de obesidad en cada región")
col_c, col_d = st.columns(2)
with col_c:
    mostrar(grafico_tendencia(filtrado),
            "Líneas con el porcentaje promedio de obesidad por periodo y nivel escolar")
with col_d:
    mostrar(grafico_dispersion(filtrado),
            "Dispersión entre porcentaje de sobrepeso y de obesidad por distrito")

# ----------------------------------------------------------------------------
st.header("Validación estadística")
st.write(
    "**La pregunta:** ¿los estudiantes de secundaria y media tienen más obesidad "
    "que los de primaria, o la diferencia que se ve en los gráficos podría ser "
    "pura casualidad?"
)
st.write(
    "Para responderla se compara cada distrito consigo mismo en el mismo periodo: "
    "su porcentaje en primaria contra su porcentaje en secundaria y media. "
    "Esta comparación usa todos los datos, sin importar los filtros."
)
m1, m2, m3 = st.columns(3)
m1.metric("Diferencia promedio", f"{prueba['diferencia']:.1f} puntos",
          help="Cuántos estudiantes más de cada 100 tienen obesidad en secundaria y media.")
m2.metric("Comparaciones hechas", f"{prueba['pares']:,}".replace(",", "."))
m3.metric("Casos donde secundaria supera a primaria", f"{prueba['pct_mayor']:.0f} %")
st.success(
    f"**Resultado:** sí hay una diferencia real. En promedio, en secundaria y media "
    f"hay unos {prueba['diferencia']:.0f} estudiantes más con obesidad por cada 100 "
    f"que en primaria, y la probabilidad de que esto sea casualidad es prácticamente nula."
)
with st.expander("Ver detalles técnicos de la prueba"):
    st.write(
        f"- Prueba t pareada (secundaria y media contra primaria, por distrito y periodo): "
        f"t = {prueba['t']:.2f}, gl = {prueba['gl']}, p = {prueba['p']:.2e}.\n"
        f"- Como verificación, la prueba t de Welch con grupos independientes da "
        f"t = {prueba['welch_t']:.2f}, p = {prueba['welch_p']:.2e}."
    )

# ----------------------------------------------------------------------------
st.header("Hallazgos")

prom_nivel = datos.groupby("nivel")["pct_obesidad"].mean()
prom_region = datos.groupby("region")["pct_obesidad"].mean().sort_values()
prom_periodo = datos.groupby("periodo")["pct_obesidad"].mean()
n_distritos = int(round(datos["distrito"].nunique(), -1))

st.subheader("¿Qué analicé?")
st.write(
    f"Revisé cuántos estudiantes de escuelas públicas del estado de Nueva York, "
    f"sin contar la ciudad de Nueva York, tienen obesidad o sobrepeso. Los datos "
    f"cubren unos {n_distritos} distritos escolares en cuatro periodos entre 2010 y "
    f"2018, y separan a los estudiantes de primaria de los de secundaria y media."
)

st.subheader("¿Qué encontré?")
st.write(
    f"Los estudiantes de secundaria y media tienen más obesidad que los de primaria: "
    f"cerca de {prom_nivel['Secundaria y media']:.0f} de cada 100 frente a "
    f"{prom_nivel['Primaria']:.0f} de cada 100. No parece cosa del azar: al comparar "
    f"cada distrito consigo mismo, en {prueba['pct_mayor']:.0f} de cada 100 casos la "
    f"secundaria y media tiene más obesidad que la primaria. El lugar también cuenta. "
    f"La región con más obesidad es "
    f"{prom_region.index[-1]} (cerca de {prom_region.iloc[-1]:.0f} de cada 100) y la "
    f"que menos, {prom_region.index[0]} (cerca de {prom_region.iloc[0]:.0f} de cada 100). "
    f"Con los años, en cambio, casi nada se movió: el porcentaje se mantuvo "
    f"alrededor de {prom_periodo.mean():.0f} de cada 100."
)

st.write(
    "También miré si los distritos con más estudiantes con sobrepeso tienen "
    "además más estudiantes con obesidad. Van un poco de la mano, pero la relación "
    "es débil: saber cuánto sobrepeso tiene un distrito casi no sirve para adivinar "
    "cuánta obesidad tiene. Y aunque ambos porcentajes suban juntos, eso no prueba "
    "que uno provoque al otro."
)

g1, g2 = st.columns(2)
with g1:
    mostrar(grafico_niveles(datos),
            "Barras con el porcentaje promedio de obesidad en primaria y en secundaria y media")
with g2:
    mostrar(grafico_regiones(datos, "¿En qué regiones hay más obesidad?"),
            "Barras con el porcentaje promedio de obesidad en cada región")

st.subheader("¿Qué significa?")
st.write(
    "La secundaria y media parece ser la etapa en que el problema crece, y la zona "
    "donde viven los estudiantes también pesa. Ojo: estos datos muestran dónde y "
    "cuándo aparece más la obesidad, no por qué. Hace falta más información, como "
    "alimentación, actividad física o ingresos de las familias, para hablar de "
    "causas."
)

st.subheader("¿Qué se recomendaría?")
st.write(
    f"Primero, reforzar los programas de alimentación y actividad física en "
    f"secundaria y media, sin descuidar la primaria. Segundo, empezar por las "
    f"regiones con porcentajes más altos, como {prom_region.index[-1]}. Tercero, "
    f"seguir midiendo los mismos distritos cada dos años: como el panorama casi no "
    f"cambió en ocho años, esa serie permitiría saber si las nuevas medidas "
    f"realmente funcionan."
)

st.divider()
st.caption("Fuente: Student Weight Status, estado de Nueva York, 2010-2018. "
           "Tarea 4, Programación para el análisis de datos, UNAD.")
