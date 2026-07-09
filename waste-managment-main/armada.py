import streamlit as st

st.header("🚛 Manajemen Armada Truk")
st.markdown("Konfigurasi inventaris armada dan pantau KPI efisiensi operasional.")

# 1. INISIALISASI LENGKAP (TAMBAH 'trucks_ready')
if 'fleet_data' not in st.session_state:
    st.session_state.fleet_data = {
        'total_trucks': 10,
        'trucks_ready': 8, # Default: 8 dari 10 ready
        'capacity_per_truck': 8.0,
        'fuel_tank_capacity': 100,
        'avg_consumption': 0.2
    }
else:
    defaults = {'total_trucks': 10, 'trucks_ready': 8, 'capacity_per_truck': 8.0, 'fuel_tank_capacity': 100, 'avg_consumption': 0.2}
    for key, value in defaults.items():
        if key not in st.session_state.fleet_data:
            st.session_state.fleet_data[key] = value

# 2. FORM INPUT
with st.container():
    with st.form("fleet_form", clear_on_submit=False):
        col1, col2 = st.columns(2)
        
        with col1:
            total_trucks = st.number_input("Total Unit Truk", min_value=1, value=st.session_state.fleet_data['total_trucks'])
            trucks_ready = st.number_input("Unit Siap Operasi (Ready)", min_value=0, max_value=total_trucks, value=st.session_state.fleet_data['trucks_ready'])
            capacity_per_truck = st.number_input("Kapasitas per Truk (ton)", min_value=1.0, value=st.session_state.fleet_data['capacity_per_truck'], format="%.2f")
            
        with col2:
            fuel_tank = st.number_input("Kapasitas Tangki Bensin (liter)", min_value=10, value=st.session_state.fleet_data['fuel_tank_capacity'])
            consumption = st.number_input("Konsumsi BBM (liter/km)", min_value=0.01, value=st.session_state.fleet_data['avg_consumption'], format="%.2f")
        
        submitted = st.form_submit_button("Simpan Konfigurasi Armada")
        
        if submitted:
            st.session_state.fleet_data = {
                'total_trucks': total_trucks,
                'trucks_ready': trucks_ready,
                'capacity_per_truck': capacity_per_truck,
                'fuel_tank_capacity': fuel_tank,
                'avg_consumption': consumption
            }
            st.toast("Konfigurasi armada berhasil diperbarui!", icon="✅")
            st.rerun()

# 3. KPI OPERASIONAL (DITAMBAH STATUS KESIAPAN)
st.markdown("---")
st.subheader("📊 Dashboard KPI Operasional")

# Kalkulasi KPI
total_cap = st.session_state.fleet_data['trucks_ready'] * st.session_state.fleet_data['capacity_per_truck']
max_range = st.session_state.fleet_data['fuel_tank_capacity'] / st.session_state.fleet_data['avg_consumption']
readiness_pct = (st.session_state.fleet_data['trucks_ready'] / st.session_state.fleet_data['total_trucks']) * 100

col_kpi1, col_kpi2, col_kpi3 = st.columns(3)

with col_kpi1:
    st.metric("Kapasitas Siap (Ready)", f"{total_cap:.2f} Ton")
with col_kpi2:
    st.metric("Jangkauan Maksimal", f"{max_range:.0f} km")
with col_kpi3:
    st.metric("Tingkat Kesiapan", f"{readiness_pct:.1f}%")

# Visualisasi progress bar kesiapan
st.markdown(f"**Status Kesiapan Armada ({st.session_state.fleet_data['trucks_ready']}/{st.session_state.fleet_data['total_trucks']} Unit Ready):**")
st.progress(readiness_pct/100)