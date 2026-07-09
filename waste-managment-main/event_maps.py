import streamlit as st
import streamlit.components.v1 as components
import requests
import json
import math
from datetime import datetime

# ───────────────────────────────────────────────────────────────
# ⚠️  PASTE API KEY TOMTOM (opsional — cuma buat layer traffic)
# ───────────────────────────────────────────────────────────────
TOMTOM_API_KEY = "4UTsmlsMZBCq09JTOx8khbGnVfJqKRp2"

BANTARGEBANG = {"nama": "TPST Bantargebang", "lat": -6.3527, "lng": 107.0023}

# Pangkalan / pool truk (titik asal armada) — hasil research Google Places
POOLS = [
    {"nama": "Pool Pinang Ranti (Jaktim)",     "lat": -6.2885, "lng": 106.8830},
    {"nama": "Pool Kalibata (Jaksel)",         "lat": -6.2730, "lng": 106.8313},
    {"nama": "Pool Pluit (Jakut)",             "lat": -6.1202, "lng": 106.7950},
    {"nama": "Pool Bambu Larangan (Jakbar)",   "lat": -6.1313, "lng": 106.7046},
    {"nama": "Pool Rawasari (Jakpus)",         "lat": -6.1800, "lng": 106.8690},
    {"nama": "Command Center Cililitan",       "lat": -6.2620, "lng": 106.8711},
]

# ───────────────────────────────────────────────────────────────
# HELPERS
# ───────────────────────────────────────────────────────────────
def haversine(a, b):
    """Jarak lurus (km) antara 2 titik (lat,lng)."""
    R = 6371.0
    la1, lo1 = math.radians(a[0]), math.radians(a[1])
    la2, lo2 = math.radians(b[0]), math.radians(b[1])
    dla, dlo = la2 - la1, lo2 - lo1
    h = math.sin(dla / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin(dlo / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))


@st.cache_data(ttl=3600, show_spinner=False)
def geocode(query):
    """Cari alamat/tempat -> koordinat (Nominatim, gratis tanpa key)."""
    try:
        r = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={"q": query, "format": "json", "limit": 6, "countrycodes": "id"},
            headers={"User-Agent": "waste-mgmt-event/1.0"},
            timeout=10,
        )
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return []


@st.cache_data(ttl=1800, show_spinner=False)
def route_multi(points):
    """Rute lewat beberapa titik. Balikin coords jalan, total km, total menit, & per-leg."""
    coord = ";".join(f"{ln},{la}" for la, ln in points)
    url = f"https://router.project-osrm.org/route/v1/driving/{coord}?overview=full&geometries=geojson"
    try:
        r = requests.get(url, timeout=20)
        if r.status_code != 200:
            return None, f"HTTP {r.status_code}"
        d = r.json()
        if d.get("code") != "Ok" or not d.get("routes"):
            return None, d.get("code", "no route")
        route = d["routes"][0]
        coords = [[la, ln] for ln, la in route["geometry"]["coordinates"]]
        legs = [{"km": lg["distance"] / 1000.0, "min": lg["duration"] / 60.0} for lg in route["legs"]]
        return {"coords": coords, "km": route["distance"] / 1000.0,
                "min": route["duration"] / 60.0, "legs": legs}, None
    except Exception as e:
        return None, str(e)


def fmt_waktu(menit):
    return f"{int(menit // 60)} jam {int(menit % 60)} mnt" if menit >= 60 else f"{int(round(menit))} menit"


# ───────────────────────────────────────────────────────────────
# UI
# ───────────────────────────────────────────────────────────────
st.header("🎪 Peta Event — Rute & Estimasi Pengangkutan Sampah")
st.caption("Cari lokasi event, sistem otomatis generate rute dari pool truk terdekat → lokasi event → Bantargebang, lengkap dengan jarak & estimasi waktu tempuh.")

api_key_valid = TOMTOM_API_KEY != "PASTE_API_KEY_LU_DI_SINI" and len(TOMTOM_API_KEY) > 10

# ── STEP 1: Cari lokasi event
st.subheader("1️⃣ Cari Lokasi Event")
sc1, sc2 = st.columns([5, 1])
q = sc1.text_input("Lokasi event", placeholder="🔍 cth: JIExpo Kemayoran, GBK, Monas, Mall Kelapa Gading",
                   label_visibility="collapsed")
if sc2.button("Cari", use_container_width=True, type="primary"):
    if q:
        hasil = geocode(q)
        if hasil:
            st.session_state.event_hasil = hasil
            st.session_state.pop("event_pilih", None)
            st.session_state.pop("event_rute", None)
        else:
            st.warning("Lokasi tidak ditemukan / server sibuk. Coba kata kunci lain.")
    else:
        st.info("Ketik dulu nama lokasi event-nya.")

# ── Pilih dari hasil pencarian
event_loc = None
if st.session_state.get("event_hasil"):
    opsi_hasil = {h["display_name"]: (float(h["lat"]), float(h["lon"])) for h in st.session_state.event_hasil}
    pilih = st.selectbox("Pilih lokasi yang tepat:", list(opsi_hasil.keys()))
    event_loc = opsi_hasil[pilih]
    st.session_state.event_pilih = {"nama": pilih.split(",")[0], "full": pilih, "ll": event_loc}

# ── STEP 2: Opsi rute
if st.session_state.get("event_pilih"):
    ev = st.session_state.event_pilih
    st.success(f"📍 Lokasi event: **{ev['nama']}** — {ev['full'][:80]}")

    st.subheader("2️⃣ Atur Rute Pengangkutan")

    # pool terdekat otomatis
    jarak_pool = [(p, haversine(ev["ll"], (p["lat"], p["lng"]))) for p in POOLS]
    jarak_pool.sort(key=lambda x: x[1])
    pool_terdekat = jarak_pool[0][0]

    o1, o2 = st.columns([3, 2])
    nama_pools = [p["nama"] for p in POOLS]
    idx_default = nama_pools.index(pool_terdekat["nama"])
    pilih_pool = o1.selectbox(
        "🏁 Pool asal truk (default: terdekat)", nama_pools, index=idx_default,
        help=f"Pool terdekat otomatis dipilih: {pool_terdekat['nama']} (±{jarak_pool[0][1]:.1f} km garis lurus)"
    )
    pool = next(p for p in POOLS if p["nama"] == pilih_pool)
    ke_bantargebang = o2.checkbox("Lanjut buang ke Bantargebang", value=True,
                                  help="Rute lengkap: Pool → Event → Bantargebang")

    # ── STEP 3: Generate
    if st.button("🗺️ Generate Rute di Peta", type="primary", use_container_width=True):
        titik = [(pool["lat"], pool["lng"]), ev["ll"]]
        label = ["🏁 " + pool["nama"], "🎪 " + ev["nama"]]
        if ke_bantargebang:
            titik.append((BANTARGEBANG["lat"], BANTARGEBANG["lng"]))
            label.append("🚩 TPST Bantargebang")
        with st.spinner("Menghitung rute jalan asli..."):
            res, err = route_multi(titik)
        if res:
            st.session_state.event_rute = {"res": res, "titik": titik, "label": label,
                                           "pool": pool, "event": ev, "ke_bg": ke_bantargebang}
        else:
            st.error(f"Rute gagal dihitung: {err}. Coba lagi beberapa detik.")
            st.session_state.pop("event_rute", None)

# ── STEP 4: Hasil (metrik + peta)
if st.session_state.get("event_rute"):
    er = st.session_state.event_rute
    res = er["res"]

    st.subheader("3️⃣ Hasil Rute Event")
    m1, m2, m3 = st.columns(3)
    m1.metric("📏 Total Jarak Tempuh", f"{res['km']:.1f} km")
    m2.metric("⏱️ Total Estimasi Waktu", fmt_waktu(res["min"]))
    m3.metric("🛣️ Titik Singgah", f"{len(er['titik'])} lokasi")

    # breakdown per leg
    legs = res["legs"]
    if len(legs) >= 1:
        st.markdown("**Rincian per segmen:**")
        for i, lg in enumerate(legs):
            asal_lbl = er["label"][i].split(" ", 1)[-1]
            tuju_lbl = er["label"][i + 1].split(" ", 1)[-1]
            st.markdown(f"- **{asal_lbl} → {tuju_lbl}**: {lg['km']:.1f} km · {fmt_waktu(lg['min'])}")

    # ── PETA
    payload = {
        "coords": res["coords"],
        "titik": [{"lat": t[0], "lng": t[1], "label": er["label"][i]} for i, t in enumerate(er["titik"])],
        "tomtom": TOMTOM_API_KEY if api_key_valid else "",
    }

    MAP_HTML = """
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <style>
      #emap { height: 520px; width: 100%; border-radius: 12px; }
      .stop { width:30px; height:30px; border-radius:50% 50% 50% 0; transform:rotate(-45deg);
              display:flex; align-items:center; justify-content:center; border:2px solid #fff;
              box-shadow:0 2px 5px rgba(0,0,0,.45); background:#1d4ed8; }
      .stop span { transform:rotate(45deg); font-size:15px; }
      .stop.s0 { background:#16a34a; } .stop.s1 { background:#eab308; } .stop.s2 { background:#dc2626; }
      .leaflet-popup-content { font-family: sans-serif; }
    </style>
    <div id="emap"></div>
    <script>
    const D = __PAYLOAD__;
    const map = L.map('emap').setView([-6.23, 106.87], 11);
    L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png',
      { attribution: '&copy; OpenStreetMap &copy; CARTO', maxZoom: 19 }).addTo(map);
    if (D.tomtom) {
      L.tileLayer('https://api.tomtom.com/traffic/map/4/tile/flow/relative0/{z}/{x}/{y}.png?key=' + D.tomtom,
        { opacity: 0.65, attribution: '&copy; TomTom Traffic' }).addTo(map);
    }
    // rute
    L.polyline(D.coords, { color:'#1d4ed8', weight:6, opacity:.9 }).addTo(map);
    // titik singgah A/B/C
    const huruf = ['A','B','C','D','E'];
    D.titik.forEach(function(t, i) {
      L.marker([t.lat, t.lng], { icon: L.divIcon({ className:'', iconSize:[30,30], iconAnchor:[15,30],
          html:'<div class="stop s'+i+'"><span>'+huruf[i]+'</span></div>' }) })
        .addTo(map).bindPopup('<b>'+huruf[i]+'.</b> '+t.label);
    });
    if (D.coords.length) map.fitBounds(D.coords, { padding:[50,50] });
    </script>
    """
    html = MAP_HTML.replace("__PAYLOAD__", json.dumps(payload))
    components.html(html, height=540, scrolling=False)

    st.caption(f"🕐 Digenerate {datetime.now().strftime('%H:%M:%S')} · Rute jalan asli via OSRM · A=Pool, terakhir=tujuan akhir")

    if st.button("🔄 Reset / Cari Event Lain"):
        for k in ["event_hasil", "event_pilih", "event_rute"]:
            st.session_state.pop(k, None)
        st.rerun()
else:
    if not st.session_state.get("event_pilih"):
        st.info("👆 Mulai dengan cari lokasi event di kolom pencarian atas.")