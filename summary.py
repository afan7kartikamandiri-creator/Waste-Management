import streamlit as st
import pandas as pd

st.header("Executive Summary & Actionable Insights")
st.markdown("Laporan ringkas otomatis untuk optimasi fasilitas dan jadwal pengambilan.")

st.info("💡 **Rekomendasi Sistem (Berdasarkan Prediksi Harian):**")
st.markdown("""
* **Optimasi Fasilitas:** Terdeteksi lonjakan di Area Stadion Utama besok lusa. Disarankan memindahkan 2 unit *Mobile Compactor* dari Pusat Kota ke Area Stadion 12 jam sebelum acara.
* **Optimasi Jam Kerja (Man-hours):** Alokasikan tambahan 16 jam kerja lembur difokuskan khusus pada shift malam (22:00 - 02:00) untuk mencegah penumpukan sampah liar pasca-event.
""")

st.subheader("Penyesuaian Jadwal Armada (Rerouting)")
df_schedule = pd.DataFrame({
    "Zona Operasional": ["Zona 1 (Pusat Kota)", "Zona 2 (Area Stadion)", "Zona 3 (Residensial)"],
    "Jadwal Reguler": ["06:00 & 18:00", "07:00 & 19:00", "06:30"],
    "Jadwal Rekomendasi AI": ["06:00 (Hanya 1x)", "07:00, 19:00, & 23:00 (Ekstra)", "06:30"],
    "Status Persetujuan": ["Tinjau", "Prioritas Tinggi", "Normal"]
})

st.dataframe(df_schedule, use_container_width=True)