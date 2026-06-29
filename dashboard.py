import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import datetime, timedelta
import folium
from streamlit_folium import folium_static

st.header("Pemetaan Spasial & Temporal Timbulan Sampah")

# Menampilkan KPI
col_kpi1, col_kpi2, col_kpi3 = st.columns(3)
col_kpi1.metric("Akurasi Prediksi Model AI", "92.4%", "+1.2%")
col_kpi2.metric("Efisiensi Armada (Idle Time)", "12 Menit", "-5 Menit")
col_kpi3.metric("Laporan Sampah Liar Harian", "3 Kasus", "-2 Kasus")

st.divider()

col_map, col_chart = st.columns([1.5, 1])

with col_map:
    st.subheader("📍 Peta Spasial Area Sibuk (Hari Ini)")
    m = folium.Map(location=[-6.200000, 106.816666], zoom_start=12)
    hotspots = [
        {"loc": [-6.21, 106.80], "vol": 120, "info": "Stadion Utama (Event Konser)"},
        {"loc": [-6.18, 106.82], "vol": 45, "info": "Pusat Kota (Normal)"},
        {"loc": [-6.22, 106.84], "vol": 80, "info": "Area Residensial (Dampak Hujan)"}
    ]
    
    for spot in hotspots:
        color = "red" if spot["vol"] > 100 else "orange" if spot["vol"] > 50 else "green"
        folium.CircleMarker(
            location=spot["loc"], radius=spot["vol"]/6,
            popup=f"{spot['info']} | Prediksi: {spot['vol']} Ton",
            color=color, fill=True, fill_color=color
        ).add_to(m)
        
    folium_static(m, width=650, height=400)
    
with col_chart:
    st.subheader("📈 Tren Temporal (7 Hari Kedepan)")
    dates = [datetime.today() + timedelta(days=i) for i in range(7)]
    vols = [np.random.randint(40, 60) if i != 3 else np.random.randint(120, 150) for i in range(7)]
    df_trend = pd.DataFrame({"Tanggal": dates, "Estimasi Tonase": vols})
    
    fig = px.line(df_trend, x="Tanggal", y="Estimasi Tonase", markers=True)
    st.plotly_chart(fig, use_container_width=True)