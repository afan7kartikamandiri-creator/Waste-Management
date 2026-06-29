import streamlit as st
import numpy as np

# --- MOCKUP MODEL AI ---
def predict_waste_and_needs(date, weather, event_scale):
    base_waste = 40 
    weather_factor = {"Cerah": 1.0, "Mendung": 1.1, "Hujan Lebat": 1.4}
    event_factor = {"Tidak Ada (Normal)": 1.0, "Lokal (<500 orang)": 1.2, "Menengah (500-2000 orang)": 1.6, "Masif (>2000 orang)": 2.5}
    
    pred_volume = base_waste * weather_factor[weather] * event_factor[event_scale]
    trucks_needed = int(np.ceil(pred_volume / 6))
    man_hours = trucks_needed * 4
    
    return pred_volume, trucks_needed, man_hours

# --- UI HALAMAN ---
st.header("Simulator Kebutuhan Fasilitas & Armada")

with st.form("simulator_form"):
    col_input1, col_input2, col_input3 = st.columns(3)
    with col_input1:
        sim_date = st.date_input("Tanggal Simulasi")
    with col_input2:
        sim_weather = st.selectbox("Prediksi Cuaca", ["Cerah", "Mendung", "Hujan Lebat"])
    with col_input3:
        sim_event = st.selectbox("Izin Keramaian", ["Tidak Ada (Normal)", "Lokal (<500 orang)", "Menengah (500-2000 orang)", "Masif (>2000 orang)"])
        
    submitted = st.form_submit_button("Jalankan Prediksi AI", type="primary")
    
if submitted:
    vol, trucks, hours = predict_waste_and_needs(sim_date, sim_weather, sim_event)
    st.success("✅ Prediksi AI berhasil di-generate!")
    
    col_res1, col_res2, col_res3 = st.columns(3)
    col_res1.metric("Estimasi Timbulan Sampah", f"{vol:.1f} Ton")
    col_res2.metric("Kebutuhan Armada", f"Butuh {trucks} Truk")
    col_res3.metric("Kebutuhan Tenaga", f"{hours} Jam Kerja")