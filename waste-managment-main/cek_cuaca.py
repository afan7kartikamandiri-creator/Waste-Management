import streamlit as st
import requests
import pandas as pd
from datetime import datetime

st.header("🌤️ Cek Cuaca Realtime — DKI Jakarta")
st.caption("Data cuaca langsung dari Open-Meteo (gratis, tanpa API key). Berguna untuk memperkirakan lonjakan volume sampah saat hujan.")

# ───────────────────────────────────────────────────────────────
# KOORDINAT WILAYAH DKI
# ───────────────────────────────────────────────────────────────
WILAYAH_KOORDINAT = {
    "Jakarta Pusat":   {"lat": -6.1862, "lon": 106.8342},
    "Jakarta Selatan": {"lat": -6.2615, "lon": 106.8106},
    "Jakarta Timur":   {"lat": -6.2250, "lon": 106.9004},
    "Jakarta Barat":   {"lat": -6.1683, "lon": 106.7588},
    "Jakarta Utara":   {"lat": -6.1388, "lon": 106.8630},
}

# ───────────────────────────────────────────────────────────────
# MAPPING KODE CUACA WMO -> deskripsi + emoji
# ───────────────────────────────────────────────────────────────
WMO_CODE = {
    0:  ("☀️", "Cerah"),
    1:  ("🌤️", "Cerah Berawan"),
    2:  ("⛅", "Berawan Sebagian"),
    3:  ("☁️", "Berawan"),
    45: ("🌫️", "Berkabut"),
    48: ("🌫️", "Kabut Beku"),
    51: ("🌦️", "Gerimis Ringan"),
    53: ("🌦️", "Gerimis Sedang"),
    55: ("🌧️", "Gerimis Lebat"),
    61: ("🌧️", "Hujan Ringan"),
    63: ("🌧️", "Hujan Sedang"),
    65: ("🌧️", "Hujan Lebat"),
    66: ("🌧️", "Hujan Beku Ringan"),
    67: ("🌧️", "Hujan Beku Lebat"),
    71: ("🌨️", "Salju Ringan"),
    73: ("🌨️", "Salju Sedang"),
    75: ("🌨️", "Salju Lebat"),
    80: ("🌦️", "Hujan Lokal Ringan"),
    81: ("🌧️", "Hujan Lokal Sedang"),
    82: ("⛈️", "Hujan Lokal Lebat"),
    95: ("⛈️", "Badai Petir"),
    96: ("⛈️", "Badai Petir + Hujan Es"),
    99: ("⛈️", "Badai Petir + Es Lebat"),
}

def deskripsi_cuaca(code):
    return WMO_CODE.get(code, ("❓", "Tidak Diketahui"))


@st.cache_data(ttl=600, show_spinner=False)  # cache 10 menit biar hemat request
def ambil_cuaca(lat, lon):
    """Ambil cuaca saat ini + prakiraan harian dari Open-Meteo."""
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        "&current=temperature_2m,relative_humidity_2m,precipitation,weather_code,wind_speed_10m,apparent_temperature"
        "&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum"
        "&timezone=Asia%2FJakarta"
        "&forecast_days=5"
    )
    try:
        resp = requests.get(url, timeout=10)
        if resp.status_code != 200:
            return None, f"HTTP {resp.status_code}"
        return resp.json(), None
    except Exception as e:
        return None, str(e)


# ───────────────────────────────────────────────────────────────
# UI
# ───────────────────────────────────────────────────────────────
col_pilih, col_refresh = st.columns([3, 1])
with col_pilih:
    wilayah = st.selectbox("📍 Pilih Wilayah", list(WILAYAH_KOORDINAT.keys()))
with col_refresh:
    st.write("")
    st.write("")
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

koord = WILAYAH_KOORDINAT[wilayah]
data, error = ambil_cuaca(koord["lat"], koord["lon"])

if error:
    st.error(f"❌ Gagal mengambil data cuaca: {error}")
    st.info("Cek koneksi internet, lalu klik Refresh Data.")
    st.stop()

# ── CUACA SAAT INI
current = data["current"]
code = current["weather_code"]
emoji, kondisi = deskripsi_cuaca(code)

st.markdown(f"### {emoji} {wilayah} — {kondisi}")
st.caption(f"Diperbarui: {current['time'].replace('T', ' ')} WIB")

c1, c2, c3, c4 = st.columns(4)
c1.metric("🌡️ Suhu", f"{current['temperature_2m']:.1f} °C",
          help=f"Terasa seperti {current['apparent_temperature']:.1f} °C")
c2.metric("💧 Kelembapan", f"{current['relative_humidity_2m']:.0f} %")
c3.metric("🌧️ Curah Hujan", f"{current['precipitation']:.1f} mm")
c4.metric("💨 Angin", f"{current['wind_speed_10m']:.1f} km/j")

# ── PERINGATAN OPERASIONAL (nyambung ke konteks sampah)
if current["precipitation"] > 5 or code in (65, 82, 95, 96, 99):
    st.warning("⚠️ **Hujan lebat/badai terdeteksi.** Volume sampah cenderung naik & jalur pengangkutan bisa terhambat. Pertimbangkan tambahan armada.")
elif current["precipitation"] > 0 or code in (61, 63, 80, 81):
    st.info("🌧️ Sedang hujan ringan–sedang. Waspadai potensi kenaikan volume sampah organik & genangan di titik TPS.")
else:
    st.success("✅ Cuaca kondusif untuk operasional pengangkutan sampah.")

st.divider()

# ── PRAKIRAAN 5 HARI
st.subheader("📅 Prakiraan 5 Hari ke Depan")
daily = data["daily"]

rows = []
for i in range(len(daily["time"])):
    d_code = daily["weather_code"][i]
    d_emoji, d_kondisi = deskripsi_cuaca(d_code)
    tanggal = datetime.strptime(daily["time"][i], "%Y-%m-%d")
    rows.append({
        "Tanggal": tanggal.strftime("%a, %d %b"),
        "Kondisi": f"{d_emoji} {d_kondisi}",
        "Suhu Min": f"{daily['temperature_2m_min'][i]:.0f}°C",
        "Suhu Max": f"{daily['temperature_2m_max'][i]:.0f}°C",
        "Total Hujan": f"{daily['precipitation_sum'][i]:.1f} mm",
    })

df = pd.DataFrame(rows)
st.dataframe(df, use_container_width=True, hide_index=True)

# ── GRAFIK CURAH HUJAN
st.subheader("📊 Tren Curah Hujan 5 Hari")
df_chart = pd.DataFrame({
    "Tanggal": [datetime.strptime(t, "%Y-%m-%d").strftime("%d %b") for t in daily["time"]],
    "Curah Hujan (mm)": daily["precipitation_sum"],
})
st.bar_chart(df_chart, x="Tanggal", y="Curah Hujan (mm)", color="#3498db")

st.caption("Sumber data: Open-Meteo API · Zona waktu Asia/Jakarta (WIB)")