
import streamlit as st
import yfinance as yf
import pandas as pd

# CONFIGURACIÓN
st.set_page_config(
    page_title="Forex AI Analyst",
    page_icon="📊",
    layout="wide"
)

# DISEÑO
st.markdown("""
<style>
.stApp {
    background-color: #0b1120;
    color: #ffffff;
}
h1, h2, h3, p {
    color: #ffffff;
}
[data-testid="stMetric"] {
    background-color: #172338;
    padding: 15px;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

# ENCABEZADO
st.title("📊 FOREX AI ANALYST")
st.caption("INTELLIGENT FOREX MARKET ANALYSIS")
st.info("Plataforma educativa de análisis histórico y simulación. No ejecuta operaciones reales.")

# SELECCIÓN
st.sidebar.title("⚙️ Panel de control")
par = st.sidebar.selectbox(
    "Selecciona un par",
    ["EUR/USD", "GBP/USD"]
)

periodo = st.sidebar.selectbox(
    "Periodo histórico",
    ["1mo", "3mo", "6mo", "1y"]
)

simbolos = {
    "EUR/USD": "EURUSD=X",
    "GBP/USD": "GBPUSD=X"
}

# DESCARGA DE DATOS
@st.cache_data(ttl=3600)
def obtener_datos(simbolo, periodo):
    return yf.download(
        simbolo,
        period=periodo,
        interval="1d",
        progress=False,
        auto_adjust=True
    )

st.subheader(f"Análisis histórico: {par}")

try:
    datos = obtener_datos(simbolos[par], periodo)

    if datos.empty:
        st.warning("No hay datos disponibles en este momento.")
        st.stop()

    cierre = datos["Close"]

    if isinstance(cierre, pd.DataFrame):
        cierre = cierre.iloc[:, 0]

    cierre = cierre.dropna()

    # INDICADORES EDUCATIVOS
    sma20 = cierre.rolling(20).mean()
    sma50 = cierre.rolling(50).mean()

    cambios = cierre.diff()
    ganancias = cambios.clip(lower=0)
    perdidas = -cambios.clip(upper=0)

    media_ganancias = ganancias.rolling(14).mean()
    media_perdidas = perdidas.rolling(14).mean()

    rs = media_ganancias / media_perdidas
    rsi = 100 - (100 / (1 + rs))

    # MÉTRICAS
    ultima = float(cierre.iloc[-1])

    anterior = (
        float(cierre.iloc[-2])
        if len(cierre) > 1 else ultima
    )

    variacion = (
        (ultima / anterior - 1) * 100
        if anterior != 0 else 0
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Último cierre", f"{ultima:.5f}")
    col2.metric("Variación diaria", f"{variacion:.2f}%")
    col3.metric(
        "RSI (14)",
        f"{float(rsi.iloc[-1]):.2f}"
        if pd.notna(rsi.iloc[-1]) else "Sin datos"
    )

    # GRÁFICO
    st.subheader("📈 Evolución histórica")

    grafico = pd.DataFrame({
        "Precio de cierre": cierre,
        "Media móvil 20": sma20,
        "Media móvil 50": sma50
    })

    st.line_chart(grafico, use_container_width=True)

    # INTERPRETACIÓN
    st.subheader("🧠 Observaciones educativas")

    if pd.notna(rsi.iloc[-1]):
        valor_rsi = float(rsi.iloc[-1])

        if valor_rsi >= 70:
            st.write("El RSI está en una zona históricamente elevada.")
        elif valor_rsi <= 30:
            st.write("El RSI está en una zona históricamente baja.")
        else:
            st.write("El RSI está en una zona intermedia.")

    if pd.notna(sma20.iloc[-1]) and pd.notna(sma50.iloc[-1]):
        if sma20.iloc[-1] > sma50.iloc[-1]:
            st.write("La media móvil corta está por encima de la larga.")
        else:
            st.write("La media móvil corta está por debajo de la larga.")

    st.caption(
        "Los indicadores describen datos pasados. "
        "No garantizan movimientos futuros."
    )

    # DATOS
    with st.expander("Consultar tabla de datos"):
        st.dataframe(datos, use_container_width=True)

except Exception as error:
    st.error("No fue posible obtener los datos históricos.")
    st.caption("Comprueba la conexión o inténtalo más tarde.")
    st.caption(f"Detalle técnico: {error}")

st.divider()
st.caption("FOREX AI ANALYST | Versión inicial educativa")
