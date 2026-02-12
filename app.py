import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# --- 1. Configuratie van de Pagina ---
st.set_page_config(page_title="EcoModel Supercomputer", layout="wide")

st.title("📈 Economische Scenario Simulator")
st.markdown("""
Deze applicatie gebruikt cloud-rekenkracht om duizenden economische scenario's te simuleren.
Voer links uw parameters in om een model te genereren.
""")

# --- 2. De Sidebar (De "Zoek" Interface) ---
st.sidebar.header("1. Model Parameters")

start_kapitaal = st.sidebar.number_input("Start Kapitaal / BBP (€)", value=100000, step=1000)
jaren = st.sidebar.slider("Looptijd (Jaren)", 1, 50, 10)
simulaties = st.sidebar.slider("Aantal Simulaties (Rekenkacht)", 100, 5000, 1000)

st.sidebar.header("2. Economische Aannames")
groei_pct = st.sidebar.slider("Verwachte Jaarlijkse Groei (%)", -5.0, 15.0, 5.0, 0.1) / 100
volatiliteit = st.sidebar.slider("Markt Onzekerheid / Volatiliteit (%)", 1.0, 50.0, 15.0, 0.1) / 100

run_button = st.sidebar.button("🚀 Draai Model")

# --- 3. De Model Logica (Monte Carlo) ---
if run_button:
    with st.spinner('De supercomputer is aan het rekenen...'):
        
        # Random seed voor reproduceerbaarheid (optioneel)
        np.random.seed(42)
        
        # Berekeningen
        dt = 1
        schokken = np.random.normal(0, volatiliteit, (jaren, simulaties))
        groei_factoren = 1 + groei_pct + schokken
        
        # Paden initialiseren
        prijs_paden = np.zeros((jaren + 1, simulaties))
        prijs_paden[0] = start_kapitaal
        
        for t in range(1, jaren + 1):
            prijs_paden[t] = prijs_paden[t - 1] * groei_factoren[t - 1]

        # Data voorbereiden voor grafieken
        laatste_waarden = prijs_paden[-1]
        gemiddelde_uitkomst = np.mean(laatste_waarden)
        best_case = np.percentile(laatste_waarden, 95)
        worst_case = np.percentile(laatste_waarden, 5)

        # --- 4. Resultaten Tonen ---
        
        # Kolommen voor statistieken
        col1, col2, col3 = st.columns(3)
        col1.metric("Slechtste Scenario (5%)", f"€ {worst_case:,.0f}")
        col2.metric("Verwachte Uitkomst", f"€ {gemiddelde_uitkomst:,.0f}")
        col3.metric("Beste Scenario (95%)", f"€ {best_case:,.0f}")

        # Grafiek 1: Alle paden (Matplotlib)
        st.subheader("Scenario Analyse")
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.plot(prijs_paden, color='blue', alpha=0.05)
        ax.plot(np.mean(prijs_paden, axis=1), color='red', linewidth=2, label='Gemiddelde')
        ax.set_title(f"Simulatie van {simulaties} mogelijke economische toekomsten")
        ax.set_ylabel("Waarde")
        ax.set_xlabel("Jaren")
        ax.grid(True, alpha=0.3)
        st.pyplot(fig)

        # Grafiek 2: Distributie
        st.subheader("Kansverdeling Eindresultaat")
        hist_values = pd.DataFrame(laatste_waarden, columns=['Eindwaarde'])
        st.bar_chart(hist_values['Eindwaarde'].value_counts(bins=20).sort_index())

        # Export mogelijkheid
        df_result = pd.DataFrame(prijs_paden)
        csv = df_result.to_csv().encode('utf-8')
        st.download_button(
            label="💾 Download ruwe data (CSV)",
            data=csv,
            file_name='economische_simulatie.csv',
            mime='text/csv',
        )

else:
    st.info("👈 Pas de parameters aan in de zijbalk en klik op 'Draai Model' om te starten.")
