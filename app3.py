import streamlit as st
import pandas as pd
import plotly.express as px

# ========================
# 1. CHARGEMENT & PREPARATION DES DONNÉES
# ========================

@st.cache_data
def load_data():
    df = pd.read_csv("defibrillateurs-du-reseau-ratp.csv", sep=";", encoding="latin1")
    df.columns = [c.strip().replace(" ", "_") for c in df.columns]

    # Nettoyage de base
    df = df.dropna(subset=["latitude", "longitude"])  # indispensable pour la carte

    return df



# ========================
# 2. VISUALISATIONS
# ========================

def plot_map(df):
    fig = px.scatter_mapbox(
        df,
        lat="latitude",
        lon="longitude",
        hover_name="Localisation",
        hover_data=["Ville", "Accès", "Accès_Libre"],
        zoom=11,
        height=600,
    )
    fig.update_layout(mapbox_style="open-street-map")
    return fig


def plot_count_localisation(df):
    counts = df["Localisation"].value_counts().reset_index()
    counts.columns = ["Localisation", "Nombre_de_defibrillateurs"]
    fig = px.bar(
        counts,
        x="Localisation",
        y="Nombre_de_defibrillateurs",
        title="Nombre de défibrillateurs par lieu",
    )
    return fig

# ========================
# 3. INTERFACE STREAMLIT
# ========================

st.set_page_config(page_title="Dashboard RATP – Défibrillateurs", layout="wide")
st.title("🩺 Dashboard RATP – Défibrillateurs du réseau")
st.subheader("Analyse interactive des défibrillateurs disponibles sur le réseau RATP")

# Chargement des données
df = load_data()
df.info()
st.sidebar.success("Données chargées ✔️")

# ========================
# FILTRES
# ========================

st.sidebar.header("Filtres")

# Filtrer par ville
ville_list = ["Toutes"] + sorted(df["Ville"].dropna().unique().tolist())
ville_choice = st.sidebar.selectbox("Choisir une ville :", ville_list)

filtered_df = df.copy()
if ville_choice != "Toutes":
    filtered_df = filtered_df[filtered_df["Ville"] == ville_choice]

# ========================
# VISUALISATION 1 : Carte
# ========================

st.header("📍 Localisation des défibrillateurs")
st.plotly_chart(plot_map(filtered_df), use_container_width=True)

# ========================
# VISUALISATION 2 : Barplot
# ========================

st.header("📦 Répartition par localisation")
st.plotly_chart(plot_count_localisation(filtered_df), use_container_width=True)

# ========================
# TABLEAU FINAL
# ========================

st.header("🧾 Données filtrées")
st.dataframe(filtered_df)

# ========================
# DOCUMENTATION
# ========================

with st.expander("📘 Documentation et choix des visualisations"):
    st.write(
        """
        ### Objectifs
        - Explorer les défibrillateurs présents dans le réseau RATP.
        - Visualiser leur emplacement sur une carte.
        - Analyser leur répartition par lieu.

        ### Colonnes utilisées
        - **Localisation** : position textuelle.
        - **Ville** : ville de l'équipement.
        - **Accès** / **Accès Libre** : conditions d'accès.
        - **latitude / longitude** : coordonnées géographiques.

        ### Visualisations
        - **Carte interactive** : exploration géographique intuitive.
        - **Barplot** : comparaison du nombre d'équipements par lieu.
        """
    )