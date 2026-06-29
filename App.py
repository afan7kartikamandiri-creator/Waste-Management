import streamlit as st

# Konfigurasi halaman harus dipanggil pertama kali
st.set_page_config(page_title="AI Waste Predictor", page_icon="♻️", layout="wide")

# --- MENDEFINISIKAN HALAMAN ---
# Format: st.Page("nama_file.py", title="Judul", icon="Ikon", default=True/False)
dashboard = st.Page("dashboard.py", title="Interactive Dashboard", icon="📊", default=True)
simulator = st.Page("simulator.py", title="Event Simulator", icon="🎛️")
summary = st.Page("summary.py", title="Executive Summary", icon="📑")

# --- INISIALISASI NAVIGASI ---
pg = st.navigation([dashboard, simulator, summary])

# Menjalankan navigasi
pg.run()