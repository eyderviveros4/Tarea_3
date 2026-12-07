"""
Dashboard: Sismos significativos en el mundo (1965-2016)
Extensión comunicativa del EDA de la Tarea 3 (mismos datos, mismas conclusiones).

Autor: Eyder Viveros Rodriguez - Grupo 25
Curso: Programación para el análisis de datos (203008069) - UNAD
Tarea 4 - Comunicación de resultados mediante dashboard interactivo
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st
from scipy import stats

# ---------------------------------------------------------------------------
# Configuración general
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Sismos en el mundo 1965-2016", page_icon="🌎", layout="wide")

ORDEN_PROF = ["Superficial", "Intermedio", "Profundo"]
# Misma paleta de la Tarea 3 (seaborn 'flare'): más oscuro = más profundo
PAL_PROF = dict(zip(ORDEN_PROF, ["#e5715e", "#c14168", "#863071"]))
ORDEN_MAG = ["Moderado (5.5-5.9)", "Fuerte (6.0-6.9)", "Mayor (7.0-7.9)", "Gran sismo (8.0+)"]
COLOR_BASE = "#4682b4"  # steelblue, el color base de los gráficos de la Tarea 3
TIPOS_ES = {
    "Earthquake": "Sismo",
    "Nuclear Explosion": "Explosión nuclear",
    "Explosion": "Explosión",
    "Rock Burst": "Estallido de roca",
}
ESTADO_ES = {"Automatic": "Automático", "Reviewed": "Revisado"}
TEXTO, TEXTO_SUAVE = "#191919", "#666666"
# Recuadro aproximado de Colombia continental (el mismo de la Tarea 3)
COL_LAT, COL_LON = (-4.3, 12.6), (-79.1, -66.8)


def fmt(n, dec=0):
    """Formato colombiano: 23.412 / 5,88"""
    s = f"{n:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


# ---------------------------------------------------------------------------
# Carga y preparación (misma limpieza de la Tarea 3), en caché
# ---------------------------------------------------------------------------
@st.cache_data
def cargar_datos(ruta="database.csv"):
    df = pd.read_csv(ruta)
    # Casi todas las fechas vienen como mm/dd/aaaa; 3 vienen en formato ISO 8601
    fecha = pd.to_datetime(df["Date"], format="%m/%d/%Y", errors="coerce")
    mal = fecha.isna()
    fecha.loc[mal] = pd.to_datetime(df.loc[mal, "Date"].str[:10], format="%Y-%m-%d")
    df["Fecha"] = fecha
    df["Año"] = df["Fecha"].dt.year.astype(int)
    df["Tipo de evento"] = df["Type"].map(TIPOS_ES).fillna(df["Type"])
    df["Estado"] = df["Status"].map(ESTADO_ES)
    # Categorías de la Parte 2 de la Tarea 3 (umbrales USGS e IRIS)
    df["Clase_Profundidad"] = pd.cut(df["Depth"], bins=[-np.inf, 70, 300, np.inf], labels=ORDEN_PROF)
    df["Clase_Magnitud"] = pd.cut(df["Magnitude"], bins=[5.5, 6.0, 7.0, 8.0, 10.0], right=False, labels=ORDEN_MAG)
    return df


df = cargar_datos()


# ---------------------------------------------------------------------------
# Utilidades de gráficos
# ---------------------------------------------------------------------------
def estilo(ax, titulo, xlabel, ylabel):
    ax.set_title(titulo, loc="left", fontsize=12, fontweight="bold", color=TEXTO)
    ax.set_xlabel(xlabel, color=TEXTO_SUAVE)
    ax.set_ylabel(ylabel, color=TEXTO_SUAVE)
    ax.tick_params(colors=TEXTO_SUAVE)
    for lado in ["top", "right"]:
        ax.spines[lado].set_visible(False)
    for lado in ["left", "bottom"]:
        ax.spines[lado].set_color("#cccccc")
    ax.grid(axis="y", color="#eeeeee")
    ax.set_axisbelow(True)


def mostrar(fig):
    st.pyplot(fig)
    plt.close(fig)  # libera memoria en cada recarga


def t_welch(datos):
    """Prueba t de Welch Automático vs Revisado. Devuelve None si algún grupo tiene menos de 2 datos."""
    auto = datos.loc[datos["Status"] == "Automatic", "Magnitude"]
    rev = datos.loc[datos["Status"] == "Reviewed", "Magnitude"]
    if len(auto) < 2 or len(rev) < 2:
        return None
    t, p = stats.ttest_ind(auto, rev, equal_var=False)
    s_comb = np.sqrt(((len(auto) - 1) * auto.var() + (len(rev) - 1) * rev.var()) / (len(auto) + len(rev) - 2))
    d = (auto.mean() - rev.mean()) / s_comb if s_comb > 0 else 0.0
    return {"auto": auto, "rev": rev, "t": t, "p": p, "d": d}


# ---------------------------------------------------------------------------
# Sidebar - filtros
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("Filtros")
    st.caption("Ajusta los filtros y todo el tablero se actualiza, menos la sección 4 (Hallazgos), que resume el análisis completo.")

    tipos = st.multiselect(
        "Tipo de evento",
        options=list(TIPOS_ES.values()),
        default=list(TIPOS_ES.values()),
        help="El 99 % de los registros son sismos; el resto son explosiones, casi todas pruebas nucleares.",
    )
    profundidades = st.multiselect(
        "Profundidad del sismo",
        options=ORDEN_PROF,
        default=ORDEN_PROF,
        help="Superficial: menos de 70 km · Intermedio: 70 a 300 km · Profundo: más de 300 km",
    )
    rango_mag = st.slider(
        "Magnitud (fuerza del sismo)",
        min_value=5.5, max_value=9.1, value=(5.5, 9.1), step=0.1,
        help="La escala es logarítmica: un sismo de 7 libera unas 30 veces más energía que uno de 6.",
    )
    rango_años = st.slider(
        "Años",
        min_value=int(df["Año"].min()), max_value=int(df["Año"].max()),
        value=(int(df["Año"].min()), int(df["Año"].max())),
        help="Prueba a mover el inicio a 1980 y mira qué pasa en la sección 3.",
    )

df_f = df[
    df["Tipo de evento"].isin(tipos)
    & df["Clase_Profundidad"].isin(profundidades)
    & df["Magnitude"].between(*rango_mag)
    & df["Año"].between(*rango_años)
]

# ---------------------------------------------------------------------------
# Encabezado
# ---------------------------------------------------------------------------
st.title("🌎 Sismos significativos en el mundo, 1965-2016")
st.markdown(
    "¿Dónde, con qué fuerza y a qué profundidad tiembla la Tierra, y qué tanto de lo que vemos en los "
    "registros depende de cómo se midió? Este tablero presenta el análisis de **23.412 eventos de magnitud "
    "5,5 o mayor** registrados por el Servicio Geológico de Estados Unidos (USGS) durante 52 años."
)

if df_f.empty:
    st.warning("Ningún registro cumple los filtros elegidos. Amplía los rangos en la barra lateral.")
    st.stop()

# ---------------------------------------------------------------------------
# 1. Exploración de datos
# ---------------------------------------------------------------------------
st.header("1. Exploración de datos")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Registros", fmt(len(df_f)))
c2.metric("Magnitud promedio", fmt(df_f["Magnitude"].mean(), 2))
desv = df_f["Magnitude"].std()
c3.metric(
    "Desviación estándar de la magnitud",
    fmt(desv, 2) if pd.notna(desv) else "—",
    help="Qué tanto cambia la fuerza de un sismo a otro. Un valor bajo indica que la mayoría tienen fuerza parecida.",
)
c4.metric(
    "Profundidad típica (mediana)",
    f"{fmt(df_f['Depth'].median(), 0)} km",
    help="La mitad de los eventos ocurre por encima de esta profundidad. Se usa la mediana porque unos pocos sismos muy profundos inflan el promedio.",
)

tabla = df_f[
    ["Fecha", "Tipo de evento", "Magnitude", "Clase_Magnitud", "Depth", "Clase_Profundidad", "Estado", "Latitude", "Longitude"]
].rename(columns={
    "Magnitude": "Magnitud", "Clase_Magnitud": "Clase de magnitud", "Depth": "Profundidad (km)",
    "Clase_Profundidad": "Clase de profundidad", "Latitude": "Latitud", "Longitude": "Longitud",
})
tabla["Fecha"] = tabla["Fecha"].dt.strftime("%Y-%m-%d")
st.dataframe(tabla.sort_values("Magnitud", ascending=False), hide_index=True, height=300)

# ---------------------------------------------------------------------------
# 2. Visualizaciones (gráficos de la Parte 3 de la Tarea 3, ahora filtrables)
# ---------------------------------------------------------------------------
st.header("2. Visualizaciones")
prof_presentes = [p for p in ORDEN_PROF if p in set(df_f["Clase_Profundidad"].astype(str))]

col_a, col_b = st.columns(2)

# Gráfico 7 de la Tarea 3: tendencia anual por clase de profundidad
with col_a:
    anual = df_f.groupby(["Año", "Clase_Profundidad"], observed=True).size().unstack(fill_value=0)
    fig, ax = plt.subplots(figsize=(6.4, 4))
    for c in prof_presentes:
        ax.plot(anual.index, anual[c], marker="o", markersize=2.5, linewidth=1.8, color=PAL_PROF[c], label=c)
    total_anual = anual.sum(axis=1)
    if 2011 in total_anual.index and total_anual.idxmax() == 2011:
        ax.annotate("2011: réplicas del\nterremoto de Japón", xy=(2011, anual.max(axis=1).loc[2011]),
                    xytext=(1988, anual.max(axis=1).max() * 0.95), fontsize=8, color=TEXTO,
                    arrowprops={"arrowstyle": "->", "color": TEXTO_SUAVE})
    estilo(ax, "Sismos registrados cada año, por profundidad", "Año", "Número de eventos")
    ax.legend(title="Profundidad", frameon=False, fontsize=8, title_fontsize=9)
    mostrar(fig)
    st.caption("Cada año se registran más sismos, sobre todo superficiales. Parte de ese aumento se debe a que hoy hay más estaciones que los detectan.")

# Gráfico 5 de la Tarea 3: violín de magnitud por clase de profundidad
with col_b:
    fig, ax = plt.subplots(figsize=(6.4, 4))
    datos_v = df_f.assign(Clase_Profundidad=df_f["Clase_Profundidad"].astype(str))
    sns.violinplot(data=datos_v, x="Clase_Profundidad", y="Magnitude", order=prof_presentes,
                   hue="Clase_Profundidad", hue_order=prof_presentes, palette=PAL_PROF, inner="quartile",
                   cut=0, density_norm="width", saturation=1, legend=False, ax=ax)
    estilo(ax, "Fuerza de los sismos según su profundidad", "Profundidad", "Magnitud")
    mostrar(fig)
    st.caption("Las tres figuras tienen forma parecida y su línea central (el valor típico) está casi a la misma altura: la profundidad no indica qué tan fuerte es un sismo.")

col_c, col_d = st.columns([3, 2])

# Gráfico 8 de la Tarea 3: ubicación, profundidad (color) y magnitud (tamaño)
with col_c:
    fig, ax = plt.subplots(figsize=(8, 4.4))
    sns.scatterplot(data=df_f.sort_values("Depth"), x="Longitude", y="Latitude", hue="Clase_Profundidad",
                    hue_order=ORDEN_PROF, palette=PAL_PROF, size="Magnitude", sizes=(3, 160),
                    alpha=0.55, linewidth=0, ax=ax)
    ax.add_patch(plt.Rectangle((COL_LON[0], COL_LAT[0]), COL_LON[1] - COL_LON[0], COL_LAT[1] - COL_LAT[0],
                               fill=False, edgecolor="black", lw=1.2, ls="--"))
    ax.text(COL_LON[0], COL_LAT[1] + 3, "Colombia", fontsize=8)
    ax.set_xlim(-180, 180)
    ax.set_ylim(-80, 90)
    estilo(ax, "¿Dónde ocurren? Color = profundidad, tamaño = fuerza", "Longitud (grados)", "Latitud (grados)")
    handles, labels = ax.get_legend_handles_labels()
    labels = [{"Clase_Profundidad": "Profundidad", "Magnitude": "Magnitud"}.get(l, l) for l in labels]
    ax.legend(handles, labels, bbox_to_anchor=(1.01, 1), loc="upper left", frameon=False, fontsize=7)
    mostrar(fig)
    st.caption("Los puntos dibujan los bordes de las placas, sobre todo alrededor del Océano Pacífico (el Cinturón de Fuego) y a lo largo de los Andes.")

# Gráfico 3 de la Tarea 3: proporción por clase de profundidad
with col_d:
    conteo = df_f["Clase_Profundidad"].value_counts().reindex(prof_presentes)
    fig, ax = plt.subplots(figsize=(4.6, 4.4))
    total_f = conteo.sum()
    ax.pie(conteo, labels=[f"{c}\n{fmt(n / total_f * 100, 1)} % ({fmt(n)})" for c, n in conteo.items()],
           startangle=90, colors=[PAL_PROF[c] for c in prof_presentes],
           wedgeprops={"edgecolor": "white", "linewidth": 2}, textprops={"fontsize": 9, "color": TEXTO})
    ax.set_title("¿A qué profundidad nacen?", loc="left", fontsize=12, fontweight="bold", color=TEXTO)
    mostrar(fig)
    st.caption("La gran mayoría nace cerca de la superficie, a menos de 70 km.")

with st.expander("🗺️ Ver los eventos en un mapa interactivo"):
    mapa = df_f[["Latitude", "Longitude"]].rename(columns={"Latitude": "lat", "Longitude": "lon"})
    st.map(mapa, latitude="lat", longitude="lon", size=15000, color="#c14168")

# ---------------------------------------------------------------------------
# 3. Validación estadística (prueba de la Parte 1 de la Tarea 3)
# ---------------------------------------------------------------------------
st.header("3. Validación estadística")
st.markdown(
    "Cada evento del catálogo aparece como **revisado** (un analista confirmó los datos) o **automático** "
    "(calculado por computador, sin revisión). **Pregunta:** ¿los eventos automáticos son realmente más "
    "fuertes que los revisados? Para responderla comparamos la magnitud promedio de ambos grupos con una "
    "prueba estadística (prueba t)."
)

res = t_welch(df_f)
if res is None:
    st.info("Para hacer la comparación, los filtros deben incluir eventos automáticos y revisados. "
            "Casi todos los automáticos son de 1965 a 1975.")
else:
    diferencia = res["auto"].mean() - res["rev"].mean()
    v1, v2, v3 = st.columns(3)
    v1.metric("Promedio de los automáticos", fmt(res["auto"].mean(), 2), help=f"{fmt(len(res['auto']))} eventos")
    v2.metric("Promedio de los revisados", fmt(res["rev"].mean(), 2), help=f"{fmt(len(res['rev']))} eventos")
    v3.metric("Diferencia", f"{fmt(abs(diferencia), 2)} puntos")

    control = t_welch(df_f[df_f["Año"] >= 1980]) if df_f["Año"].min() < 1980 else None

    if res["p"] < 0.05:
        mas = "automáticos" if diferencia > 0 else "revisados"
        st.success(
            f"**En palabras sencillas:** los eventos {mas} son, en promedio, más fuertes "
            f"({fmt(abs(diferencia), 2)} puntos de magnitud), y la diferencia no parece casualidad."
        )
        if control is not None and control["p"] >= 0.05:
            st.warning(
                "**Pero ojo, la explicación no es el tipo de registro, sino la época.** Casi todos los eventos "
                "automáticos (97 %) son de 1965 a 1975, cuando la red mundial de estaciones solo alcanzaba a "
                "detectar los sismos más grandes. Si se miran solo los eventos desde 1980, la diferencia "
                f"desaparece ({fmt(control['auto'].mean(), 2)} frente a {fmt(control['rev'].mean(), 2)}). "
                "Una diferencia real en los datos no siempre significa lo que parece."
            )
    else:
        st.info(
            "**En palabras sencillas:** con los filtros actuales no hay evidencia de que los eventos automáticos "
            "y los revisados tengan distinta fuerza promedio; la diferencia observada podría ser casualidad. "
            + ("Esto coincide con el análisis: desde 1980, cuando las estaciones ya detectaban bien los sismos "
               "moderados, la diferencia desaparece." if df_f["Año"].min() >= 1980 else "")
        )

    with st.expander("Detalle técnico (para analistas)"):
        lineas = [
            "- Prueba t de Welch para dos muestras independientes (`scipy.stats.ttest_ind`, `equal_var=False`), α = 0,05",
            "- H₀: μ Automático = μ Revisado · H₁: μ Automático ≠ μ Revisado",
            f"- Con los filtros actuales: n automático = {len(res['auto'])}, n revisado = {len(res['rev'])}, "
            f"t = {res['t']:.3f}, p = {res['p']:.3e}, d de Cohen = {res['d']:.2f}",
        ]
        if control is not None:
            lineas.append(f"- Control con eventos desde 1980: t = {control['t']:.3f}, p = {control['p']:.3f}")
        lineas.append("- Resultado de la Tarea 3 (todos los datos): t = 15,275, p = 6,2 × 10⁻⁵¹, d = 0,33; "
                      "desde 1980: t = 0,653, p = 0,516 (no se rechaza H₀)")
        st.markdown("\n".join(lineas))

# ---------------------------------------------------------------------------
# 4. Hallazgos para tomadores de decisiones (siempre con todos los datos)
# ---------------------------------------------------------------------------
st.header("4. Hallazgos: lo que dicen los datos")
st.caption("Esta sección resume el análisis completo (los 23.412 eventos de 1965 a 2016) y no cambia con los filtros.")

total = len(df)
clase_mag = df["Clase_Magnitud"].value_counts().reindex(ORDEN_MAG)
pct_moderado = clase_mag.iloc[0] / total * 100
siete_o_mas = int(clase_mag.iloc[2] + clase_mag.iloc[3])
pct_superficial = (df["Clase_Profundidad"] == "Superficial").mean() * 100
colombia = df[df["Latitude"].between(*COL_LAT) & df["Longitude"].between(*COL_LON)]

st.subheader("¿Qué analicé?")
st.markdown(
    f"Analicé el registro mundial de sismos fuertes del Servicio Geológico de Estados Unidos: **{fmt(total)} "
    "eventos de magnitud 5,5 o mayor** ocurridos entre 1965 y 2016, con su fecha, ubicación, profundidad, "
    "fuerza y si el dato fue revisado por un analista. El 99 % son sismos naturales; el resto son explosiones, "
    "casi todas pruebas nucleares. Me interesa porque Colombia está en una de las zonas más sísmicas del planeta."
)

st.subheader("¿Qué encontré?")
st.markdown(
    f"1. **La mayoría de los sismos son moderados.** Casi 7 de cada 10 ({fmt(pct_moderado, 0)} %) están entre "
    f"5,5 y 5,9. Los de 7 o más son pocos: {siete_o_mas} en 52 años, unos 14 por año en todo el planeta, y solo "
    f"{int(clase_mag.iloc[3])} llegaron a 8 o más.\n"
    f"2. **8 de cada 10 nacen cerca de la superficie**, a menos de 70 km de profundidad ({fmt(pct_superficial, 0)} %).\n"
    "3. **La profundidad no indica qué tan fuerte será un sismo.** Los superficiales y los profundos tienen la "
    "misma fuerza típica (5,8).\n"
    "4. **Cada año se registran más sismos**, unos 4 más por año en promedio: de 234 en 1966 a 713 en 2011, año "
    "de las réplicas del gran terremoto de Japón. Al mismo tiempo, la fuerza promedio bajó un poco: hoy se "
    "detectan más sismos moderados que antes se escapaban.\n"
    "5. **Los eventos registrados en modo automático parecían más fuertes, pero era un efecto de la época:** casi "
    "todos son de 1965 a 1975, y desde 1980 la diferencia desaparece.\n"
    f"6. **En Colombia hubo {len(colombia)} eventos de este tamaño.** Casi todos fueron superficiales o "
    "intermedios. Sobresalen el *nido sísmico de Bucaramanga*, un punto donde tiembla con frecuencia a unos "
    "160 km de profundidad, y un sismo de magnitud 8 en 1970 a 645 km bajo el sur del país."
)

g1, g2 = st.columns(2)
with g1:
    fig, ax = plt.subplots(figsize=(6, 3.6))
    etiquetas = ["Moderado\n5,5-5,9", "Fuerte\n6,0-6,9", "Mayor\n7,0-7,9", "Gran sismo\n8 o más"]
    barras = ax.bar(etiquetas, clase_mag.values, color=COLOR_BASE, width=0.6)
    for b, v in zip(barras, clase_mag.values):
        ax.text(b.get_x() + b.get_width() / 2, v, fmt(v), ha="center", va="bottom", fontsize=9, color=TEXTO)
    estilo(ax, "Casi 7 de cada 10 sismos son moderados", "", "Número de eventos")
    mostrar(fig)
with g2:
    conteo_col = colombia["Clase_Profundidad"].value_counts().reindex(ORDEN_PROF)
    fig, ax = plt.subplots(figsize=(6, 3.6))
    etiquetas = ["Superficial\nmenos de 70 km", "Intermedio\n70-300 km", "Profundo\nmás de 300 km"]
    barras = ax.bar(etiquetas, conteo_col.values, color=[PAL_PROF[p] for p in ORDEN_PROF], width=0.6)
    for b, v in zip(barras, conteo_col.values):
        ax.text(b.get_x() + b.get_width() / 2, v, fmt(v), ha="center", va="bottom", fontsize=9, color=TEXTO)
    estilo(ax, "En Colombia, casi todos son superficiales o intermedios", "", "Número de eventos")
    mostrar(fig)

st.subheader("¿Qué significa?")
st.markdown(
    "- Los sismos moderados son el escenario más frecuente. Los muy fuertes son raros, pero **cada año ocurre "
    "más de una decena en el mundo**, así que no son algo excepcional a escala global.\n"
    "- Como casi todos ocurren cerca de la superficie, que es donde suelen sentirse con más intensidad, la mayor "
    "parte del riesgo está en los sismos poco profundos.\n"
    "- La profundidad y la fuerza de un sismo prácticamente **no van de la mano**: saber que un sismo fue profundo "
    "o superficial no permite anticipar qué tan fuerte será. Ojo: esto habla de la energía que libera el sismo, no "
    "de cuánto se siente; uno superficial suele sacudir más el suelo que uno profundo de la misma fuerza.\n"
    "- **Que haya más registros no significa que la Tierra tiemble más.** Buena parte del aumento se explica por "
    "mejores instrumentos. Por la misma razón, comparar épocas distintas sin tener esto en cuenta lleva a "
    "conclusiones equivocadas, como pasó con los registros automáticos."
)

st.subheader("¿Qué se recomendaría?")
st.markdown(
    "1. **Priorizar la preparación en las zonas del Pacífico y de los Andes**; en Colombia, la costa pacífica y "
    "la zona de Bucaramanga, con planes de emergencia y construcciones sismorresistentes.\n"
    "2. **Planear para lo frecuente y para lo raro:** simulacros pensando en sismos moderados, que son los más "
    "comunes, y protocolos para un evento de magnitud 7 o más.\n"
    "3. **No usar la profundidad como única señal de peligro.** Para priorizar recursos conviene combinar la "
    "fuerza del sismo con la distancia a las ciudades y la calidad de las construcciones.\n"
    "4. **Comparar períodos con cuidado:** para ver tendencias, usar datos desde 1980, cuando la red de "
    "estaciones ya era comparable, antes de concluir que algo cambió."
)

st.divider()
st.caption(
    "Fuente: U.S. Geological Survey (USGS), *Significant Earthquakes, 1965-2016* (Kaggle). "
    "Análisis exploratorio desarrollado en la Tarea 3. "
    "Elaborado por Eyder Viveros Rodriguez · Grupo 25 · Programación para el análisis de datos · UNAD · 2026."
)
