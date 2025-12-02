import streamlit as st
import pandas as pd
import plotly.express as px

# --- 1. CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(
    page_title="Optimizador Nutricional",
    page_icon="🥑",
    layout="wide"
)

# --- 2. CSS PERSONALIZADO (Estética Morada y Compacta) ---
st.markdown("""
<style>
    /* Ocultar barra lateral y footer */
    section[data-testid="stSidebar"] {display: none;}
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Reducir márgenes para que todo quepa en una pantalla */
    .block-container {
        padding-top: 1rem;
        padding-bottom: 2rem;
        padding-left: 2rem;
        padding-right: 2rem;
    }

    /* Estilo de Tarjetas de Resultados (Morado Oscuro) */
    div[data-testid="metric-container"] {
        background-color: #2E0249; 
        border: 1px solid #A91079;
        padding: 10px;
        border-radius: 8px;
        color: white;
    }
    
    /* Títulos */
    h1, h2, h3, h4 {
        color: #570A57;
        white-space: nowrap; /* Evita que se corte */
        overflow: visible;
    }
</style>
""", unsafe_allow_html=True)

# --- 3. CARGA DE DATOS ---
@st.cache_data
def cargar_datos():
    try:
        df = pd.read_csv("Food_Nutrition_Dataset.csv")
        cols = ['calories', 'protein', 'carbs', 'fat', 'iron', 'vitamin_c']
        # Limpieza rápida de nulos
        for c in cols:
            if c in df.columns:
                df[c] = pd.to_numeric(df[c], errors='coerce').fillna(0)
        return df
    except:
        return pd.DataFrame()

df = cargar_datos()
if df.empty:
    st.error("No se encontró el archivo CSV.")
    st.stop()

# --- 4. BARRA DE CONTROLES SUPERIOR (En vez de Sidebar) ---
st.markdown("### Elige Macronutriente")

# Contenedor superior de filtros
c_filt1, c_filt2 = st.columns([1, 2])

with c_filt1:
    opciones = {"Proteína": "protein", "Carbohidratos": "carbs", "Hierro": "iron", "Vitamina C": "vitamin_c"}
    seleccion = st.selectbox("Nutriente a Maximizar:", list(opciones.keys()))
    col_obj = opciones[seleccion]
    
with c_filt2:
    st.info("Encuentra alimentos altos en **" + seleccion + "** y bajos en **Grasa**.")

# Usamos todo el dataset (df_final es df)
df_final = df.copy()

st.markdown("---")

# --- 5. VISUALIZACIÓN PRINCIPAL (GRÁFICO ARRIBA) ---

if not df_final.empty:
    # Scatter Plot Mejorado: Ocupa todo el ancho
    fig_scatter = px.scatter(df_final, 
                            x="fat", 
                            y=col_obj, 
                            color="category", 
                            size="calories", 
                            hover_name="food_name",
                            hover_data=["calories", "fat", col_obj],
                            title="",
                            labels={"fat": "Grasa (g)", col_obj: f"{seleccion} (g/mg)", "category": "Categoría"},
                            height=550) # Aumenté un poco la altura para evitar cortes
    
    # Ajustes visuales
    fig_scatter.update_layout(
        margin=dict(l=40, r=40, t=30, b=40), # Márgenes más generosos
        plot_bgcolor="rgba(240, 240, 240, 0.5)", 
        xaxis=dict(gridcolor='white'),
        yaxis=dict(gridcolor='white'),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1) 
    )
    
    # Líneas promedio
    prom_fat = df_final['fat'].mean()
    prom_obj = df_final[col_obj].mean()
    fig_scatter.add_vline(x=prom_fat, line_dash="dot", line_color="#570A57", annotation_text="Media Grasa")
    fig_scatter.add_hline(y=prom_obj, line_dash="dot", line_color="#570A57", annotation_text="Media Objetivo")
    
    st.plotly_chart(fig_scatter, use_container_width=True)

st.markdown("---")

# --- 6. TOP ELECCIÓN (ABAJO Y EN COLUMNAS) ---

st.markdown("### 🏆 Top 3 Elecciones")
st.caption("Los mejores candidatos matemáticamente optimizados (Bajos en grasa, altos en nutriente).")

if not df_final.empty:
    # --- LÓGICA MATEMÁTICA ---
    limite_grasa = df_final['fat'].median()
    if limite_grasa == 0: limite_grasa = df_final['fat'].mean()
    
    candidatos = df_final[df_final['fat'] <= limite_grasa]
    if candidatos.empty: candidatos = df_final 
    
    top = candidatos.sort_values(by=col_obj, ascending=False).head(3)
    
    # Usamos 3 columnas para mostrar a los ganadores como un podio
    col1, col2, col3 = st.columns(3)
    columnas = [col1, col2, col3]
    
    for i, (idx, row) in enumerate(top.iterrows()):
        with columnas[i]: # Coloca cada tarjeta en su columna correspondiente
            # Color diferente para el #1
            bg_color = "#F806CC" if i == 0 else "#570A57"
            emoji = "🥇" if i == 0 else "🥈" if i == 1 else "🥉"
            
            st.markdown(f"""
            <div style="background-color:{bg_color}; padding:20px; border-radius:15px; margin-bottom:15px; color:white; box-shadow: 0 4px 8px rgba(0,0,0,0.2); text-align: center;">
                <h2 style="margin:0; color:white;">{emoji}</h2>
                <h3 style="margin:10px 0; color:white; font-size: 1.2rem; white-space: normal;">{row['food_name']}</h3>
                <hr style="margin: 10px 0; border-color: rgba(255,255,255,0.3);">
                <div style="font-size: 1.1em; font-weight: bold;">
                    ⬆️ {seleccion}: {row[col_obj]}<br>
                    ⬇️ Grasa: {row['fat']}g
                </div>
                <div style="margin-top:10px; font-size:0.9em; opacity:0.8;">
                    🔥 {row['calories']} kcal <br> 🏷️ {row['category']}
                </div>
            </div>
            """, unsafe_allow_html=True)
else:
    st.warning("No hay datos disponibles.")