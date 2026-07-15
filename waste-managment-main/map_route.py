import streamlit as st
import streamlit.components.v1 as components
import requests
import json
import math
import pandas as pd
from datetime import datetime
import datetime as dt
import event_store as ES
import datetime as dt
import event_store as ES

# ───────────────────────────────────────────────────────────────
# ⚠️  PASTE API KEY TOMTOM (opsional — cuma buat layer traffic)
# ───────────────────────────────────────────────────────────────
TOMTOM_API_KEY = "API PASTE SINI"

BANTARGEBANG = {"nama": "TPST Bantargebang", "lat": -6.3527, "lng": 107.0023}

# ───────────────────────────────────────────────────────────────
# DATA RUTE HARIAN (5 wilayah)
# ───────────────────────────────────────────────────────────────
RUTE_DATA = {
    "Jakarta Selatan": {"warna": "#e74c3c", "jam_operasi": "01.00 – 04.30 WIB", "jenis_truk": "Compactor + Dump Truck",
        "urutan": [
            {"nama": "Pool Pesanggrahan",        "lat": -6.2677, "lng": 106.7714, "tipe": "🏁 Pool",  "keterangan": "START — Pool Pesanggrahan (Jl. Deplu Raya)"},
            {"nama": "TPS Lapangan Blok S",       "lat": -6.2432, "lng": 106.8003, "tipe": "🗑️ TPS",  "keterangan": "STOP 1 — Kebayoran Baru & Blok S"},
            {"nama": "TPS Antam Jagakarsa",       "lat": -6.3351, "lng": 106.8318, "tipe": "🗑️ TPS",  "keterangan": "STOP 2 — Jagakarsa via Jl. Fatmawati"},
            {"nama": "TPS Kampung Kandang",       "lat": -6.3425, "lng": 106.8244, "tipe": "🗑️ TPS",  "keterangan": "STOP 3 — Jagakarsa selatan (Jl. M. Kahfi 1)"},
            {"nama": "Gerbang Tol Lenteng Agung", "lat": -6.3200, "lng": 106.8490, "tipe": "🛣️ Tol",  "keterangan": "MASUK TOL — JORR arah Timur"},
            {"nama": "TPST Bantargebang",         "lat": -6.3527, "lng": 107.0023, "tipe": "🚩 AKHIR", "keterangan": "END — Bongkar di Bantargebang"},
        ]},
    "Jakarta Timur": {"warna": "#e67e22", "jam_operasi": "23.00 – 02.00 WIB", "jenis_truk": "Arm Roll",
        "urutan": [
            {"nama": "Pool Pinang Ranti",          "lat": -6.2885, "lng": 106.8830, "tipe": "🏁 Pool",  "keterangan": "START — Pool Pinang Ranti, Makasar"},
            {"nama": "TPS Pulogadung",             "lat": -6.1936, "lng": 106.9003, "tipe": "🗑️ TPS",  "keterangan": "STOP 1 — Kawasan industri Pulogadung"},
            {"nama": "TPS Pasar Induk Kramat Jati","lat": -6.2774, "lng": 106.8727, "tipe": "🗑️ TPS",  "keterangan": "STOP 2 — Pasar Induk Kramat Jati"},
            {"nama": "TPS Duren Sawit",            "lat": -6.2325, "lng": 106.9059, "tipe": "🗑️ TPS",  "keterangan": "STOP 3 — Duren Sawit"},
            {"nama": "Gerbang Tol Halim",          "lat": -6.2620, "lng": 106.8980, "tipe": "🛣️ Tol",  "keterangan": "MASUK TOL — Tol Jakarta-Cikampek"},
            {"nama": "TPST Bantargebang",          "lat": -6.3527, "lng": 107.0023, "tipe": "🚩 AKHIR", "keterangan": "END — Bongkar di Bantargebang"},
        ]},
    "Jakarta Utara": {"warna": "#3498db", "jam_operasi": "Malam – Subuh", "jenis_truk": "Dump Truck + Trailer (SPA Sunter)",
        "urutan": [
            {"nama": "Pool Pluit",         "lat": -6.1202, "lng": 106.7950, "tipe": "🏁 Pool",  "keterangan": "START — Pool Pluit"},
            {"nama": "TPS Pademangan",     "lat": -6.1350, "lng": 106.8320, "tipe": "🗑️ TPS",  "keterangan": "STOP 1 — Pademangan & Ancol"},
            {"nama": "TPS Kelapa Gading",  "lat": -6.1550, "lng": 106.9100, "tipe": "🗑️ TPS",  "keterangan": "STOP 2 — Kelapa Gading"},
            {"nama": "SPA Sunter",         "lat": -6.1490, "lng": 106.8780, "tipe": "🏭 SPA",  "keterangan": "TRANSIT — Dipres & pindah ke Trailer"},
            {"nama": "Gerbang Tol Sunter", "lat": -6.1620, "lng": 106.8920, "tipe": "🛣️ Tol",  "keterangan": "MASUK TOL — Tol JORR Timur"},
            {"nama": "TPST Bantargebang",  "lat": -6.3527, "lng": 107.0023, "tipe": "🚩 AKHIR", "keterangan": "END — Bongkar di Bantargebang"},
        ]},
    "Jakarta Barat": {"warna": "#9b59b6", "jam_operasi": "02.00 – 05.00 WIB", "jenis_truk": "Dump Truck + Compactor",
        "urutan": [
            {"nama": "Pool Bambu Larangan",  "lat": -6.1313, "lng": 106.7046, "tipe": "🏁 Pool",  "keterangan": "START — Pool Kalideres"},
            {"nama": "TPS Kalideres",        "lat": -6.1308, "lng": 106.7070, "tipe": "🗑️ TPS",  "keterangan": "STOP 1 — Kalideres"},
            {"nama": "TPS Grogol Petamburan","lat": -6.1677, "lng": 106.7930, "tipe": "🗑️ TPS",  "keterangan": "STOP 2 — Grogol via Jl. Daan Mogot"},
            {"nama": "TPS Tambora",          "lat": -6.1389, "lng": 106.8072, "tipe": "🗑️ TPS",  "keterangan": "STOP 3 — Tambora/Angke"},
            {"nama": "Gerbang Tol Jelambar", "lat": -6.1530, "lng": 106.7870, "tipe": "🛣️ Tol",  "keterangan": "MASUK TOL — JORR W1/W2"},
            {"nama": "TPST Bantargebang",    "lat": -6.3527, "lng": 107.0023, "tipe": "🚩 AKHIR", "keterangan": "END — Bongkar di Bantargebang"},
        ]},
    "Jakarta Pusat": {"warna": "#27ae60", "jam_operasi": "Sebelum 05.00 WIB", "jenis_truk": "Compactor Hidrolik",
        "urutan": [
            {"nama": "Pool Rawasari",             "lat": -6.1800, "lng": 106.8690, "tipe": "🏁 Pool",  "keterangan": "START — Pool Rawasari, Cempaka Putih"},
            {"nama": "TPS Kemayoran",             "lat": -6.1546, "lng": 106.8527, "tipe": "🗑️ TPS",  "keterangan": "STOP 1 — Kemayoran & Johar Baru"},
            {"nama": "TPS Pasar Tanah Abang",     "lat": -6.1871, "lng": 106.8207, "tipe": "🗑️ TPS",  "keterangan": "STOP 2 — Tanah Abang"},
            {"nama": "SPA Menteng Dalam",         "lat": -6.2230, "lng": 106.8460, "tipe": "🏭 SPA",  "keterangan": "TRANSIT — Konsolidasi & air lindi"},
            {"nama": "Gerbang Tol Cempaka Putih", "lat": -6.1880, "lng": 106.8760, "tipe": "🛣️ Tol",  "keterangan": "MASUK TOL — Tol Dalam Kota"},
            {"nama": "TPST Bantargebang",         "lat": -6.3527, "lng": 107.0023, "tipe": "🚩 AKHIR", "keterangan": "END — Bongkar di Bantargebang"},
        ]},
}

# Pangkalan/Dipo (truk mangkal) — research Google Places
DEPOT_ARMADA = [
    {"nama": "Command Center DLH DKI (Cililitan)",  "lat": -6.2620, "lng": 106.8711, "truk": 45, "info": "Kantor pusat + kendali GPS truk DKI"},
    {"nama": "Pool Sudin LH Jaktim (Pinang Ranti)", "lat": -6.2885, "lng": 106.8830, "truk": 60, "info": "Pool armada utama Jaktim (24 jam)"},
    {"nama": "Pool Sudin LH Jaksel (Kalibata)",     "lat": -6.2730, "lng": 106.8313, "truk": 45, "info": "Pool armada utama Jaksel"},
    {"nama": "Dipo Ciliwung (Tebet)",               "lat": -6.2422, "lng": 106.8622, "truk": 12, "info": "Depo sampah — parkir & muat truk"},
    {"nama": "Dipo Sentral Tebet Barat",            "lat": -6.2340, "lng": 106.8514, "truk": 10, "info": "Depo sampah penyisir Tebet"},
    {"nama": "Dipo Tanjung Selor (Gambir)",         "lat": -6.1711, "lng": 106.8047, "truk": 8,  "info": "Depo sampah Jakarta Pusat"},
    {"nama": "Dipo Mentas (Menteng Atas)",          "lat": -6.2207, "lng": 106.8383, "truk": 8,  "info": "Depo sampah Setiabudi/Menteng Atas"},
]

# POOL untuk alokasi armada event (dengan jumlah truk siap)
POOLS = [
    {"nama": "Pool Pinang Ranti (Jaktim)",   "lat": -6.2885, "lng": 106.8830, "truk_ready": 60, "warna": "#e67e22"},
    {"nama": "Pool Bambu Larangan (Jakbar)", "lat": -6.1313, "lng": 106.7046, "truk_ready": 50, "warna": "#9b59b6"},
    {"nama": "Pool Kalibata (Jaksel)",       "lat": -6.2730, "lng": 106.8313, "truk_ready": 45, "warna": "#e74c3c"},
    {"nama": "Pool Pluit (Jakut)",           "lat": -6.1202, "lng": 106.7950, "truk_ready": 40, "warna": "#3498db"},
    {"nama": "Pool Rawasari (Jakpus)",       "lat": -6.1800, "lng": 106.8690, "truk_ready": 32, "warna": "#27ae60"},
]

# ───────────────────────────────────────────────────────────────
# HELPERS
# ───────────────────────────────────────────────────────────────
def haversine(a, b):
    R = 6371.0
    la1, lo1 = math.radians(a[0]), math.radians(a[1])
    la2, lo2 = math.radians(b[0]), math.radians(b[1])
    dla, dlo = la2 - la1, lo2 - lo1
    h = math.sin(dla / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin(dlo / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))


@st.cache_data(ttl=3600, show_spinner=False)
def osrm_route(points):
    """Rute lewat beberapa titik (lat,lng). Balikin coords jalan, km, menit, legs."""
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
        return {"coords": coords, "km": route["distance"] / 1000.0, "min": route["duration"] / 60.0, "legs": legs}, None
    except Exception as e:
        return None, str(e)


@st.cache_data(ttl=3600, show_spinner=False)
def geocode(query):
    try:
        r = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={"q": query, "format": "json", "limit": 6, "countrycodes": "id"},
            headers={"User-Agent": "waste-mgmt-event/1.0"}, timeout=10,
        )
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return []


def fmt_waktu(menit):
    return f"{int(menit // 60)} jam {int(menit % 60)} mnt" if menit >= 60 else f"{int(round(menit))} menit"


def alokasi_pool(event_ll, truk_dibutuhkan):
    """Ambil truk dari pool TERDEKAT dulu; kalau kurang lanjut ke pool berikutnya, secukupnya."""
    urut = sorted(POOLS, key=lambda p: haversine(event_ll, (p["lat"], p["lng"])))
    alok, sisa = [], truk_dibutuhkan
    for p in urut:
        if sisa <= 0:
            break
        ambil = min(p["truk_ready"], sisa)
        if ambil <= 0:
            continue
        alok.append({"pool": p, "truk": ambil, "jarak": haversine(event_ll, (p["lat"], p["lng"]))})
        sisa -= ambil
    return alok, max(0, sisa)


TIPE_EMOJI = {"🏁 Pool": "🏁", "🗑️ TPS": "🗑️", "🏭 SPA": "🏭", "🛣️ Tol": "🛣️", "🚩 AKHIR": "🚩"}
api_key_valid = TOMTOM_API_KEY != "PASTE_API_KEY_LU_DI_SINI" and len(TOMTOM_API_KEY) > 10

st.header("🗺️ Peta Operasional Sampah DKI Jakarta")

tab_armada, tab_event = st.tabs(["🚛 Rute Armada (Harian)", "🎪 Peta Event"])

# ═══════════════════════════════════════════════════════════════
# TAB 1 — RUTE ARMADA HARIAN
# ═══════════════════════════════════════════════════════════════
with tab_armada:
    with st.expander("⚙️ Pengaturan Peta", expanded=False):
        cset1, cset2 = st.columns(2)
        with cset1:
            wilayah_pilih = st.multiselect("Tampilkan Wilayah:", list(RUTE_DATA.keys()), default=list(RUTE_DATA.keys()))
            truk_animasi = st.toggle("🚛 Animasi Truk Berjalan", value=True)
            kecepatan = 5  # kecepatan truk (fixed, slider dihapus)
        with cset2:
            if truk_animasi and wilayah_pilih:
                wilayah_truk = st.multiselect("Truk jalan di wilayah:", wilayah_pilih, default=wilayah_pilih)
            else:
                wilayah_truk = []
            tampil_depot = st.toggle("🅿️ Tampilkan Dipo/Pool Truk", value=True)
            if api_key_valid:
                tampil_traffic = st.toggle("🚦 Traffic Realtime", value=True)
                traffic_opacity = st.slider("Opacity Traffic", 0.1, 1.0, 0.7, 0.1)
            else:
                tampil_traffic, traffic_opacity = False, 0.7

    # ambil rute pergi + pulang
    rute_koordinat, rute_pulang, rute_error = {}, {}, {}
    real_count = 0
    if wilayah_pilih:
        with st.spinner("🔄 Mengambil rute jalan (OSRM)..."):
            for w in wilayah_pilih:
                wp = [(t["lat"], t["lng"]) for t in RUTE_DATA[w]["urutan"]]
                res, err = osrm_route(wp)
                if res:
                    rute_koordinat[w] = res["coords"]; real_count += 1; rute_error[w] = None
                else:
                    rute_koordinat[w] = wp; rute_error[w] = err
                pool = RUTE_DATA[w]["urutan"][0]; akhir = RUTE_DATA[w]["urutan"][-1]
                pres, _ = osrm_route([(akhir["lat"], akhir["lng"]), (pool["lat"], pool["lng"])])
                rute_pulang[w] = pres["coords"] if pres else [[akhir["lat"], akhir["lng"]], [pool["lat"], pool["lng"]]]

    routes_payload = {}
    for w in wilayah_pilih:
        routes_payload[w] = {
            "color": RUTE_DATA[w]["warna"], "coords": rute_koordinat[w], "returnCoords": rute_pulang[w],
            "points": [{"lat": t["lat"], "lng": t["lng"], "tipe": t["tipe"], "nama": t["nama"], "ket": t["keterangan"]}
                       for t in RUTE_DATA[w]["urutan"]],
        }

    payload = {
        "routes": routes_payload, "depots": DEPOT_ARMADA if tampil_depot else [],
        "anim": wilayah_truk if truk_animasi else [], "speed": kecepatan, "bantargebang": BANTARGEBANG,
        "tomtom": TOMTOM_API_KEY if (api_key_valid and tampil_traffic) else "", "trafficOpacity": traffic_opacity,
    }

    ARMADA_HTML = """
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <style>
      #amap { height:540px; width:100%; border-radius:12px; }
      .truck-wrap{position:relative;width:46px;height:46px;}
      .truck-halo{position:absolute;left:50%;top:50%;width:34px;height:34px;margin:-17px 0 0 -17px;border-radius:50%;opacity:.4;animation:pulse 1.4s ease-out infinite;}
      .truck-emoji{position:absolute;left:50%;top:50%;font-size:28px;line-height:1;transform:translate(-50%,-50%);filter:drop-shadow(0 2px 3px rgba(0,0,0,.55));}
      @keyframes pulse{0%{transform:scale(.7);opacity:.55}70%{transform:scale(1.7);opacity:0}100%{opacity:0}}
      .depot-wrap{position:relative;width:40px;height:40px;}
      .depot-emoji{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);font-size:22px;filter:drop-shadow(0 1px 2px rgba(0,0,0,.45));opacity:.95;}
      .depot-badge{position:absolute;right:-3px;top:-3px;background:#111;color:#fff;font:700 10px sans-serif;border-radius:10px;padding:1px 5px;border:1px solid #fff;}
      .pt{width:26px;height:26px;border-radius:50%;background:#fff;border:2px solid #888;display:flex;align-items:center;justify-content:center;font-size:13px;box-shadow:0 1px 3px rgba(0,0,0,.3);}
      .bg-flag{font-size:30px;filter:drop-shadow(0 2px 4px rgba(0,0,0,.55));}
      .leaflet-popup-content{font-family:sans-serif;}
    </style>
    <div id="amap"></div>
    <script>
    const DATA = __PAYLOAD__;
    const map = L.map('amap').setView([-6.23,106.87],11);
    L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png',{attribution:'&copy; OpenStreetMap &copy; CARTO',maxZoom:19}).addTo(map);
    if(DATA.tomtom){
      L.tileLayer('https://api.tomtom.com/traffic/map/4/tile/flow/relative0/{z}/{x}/{y}.png?key='+DATA.tomtom,{opacity:DATA.trafficOpacity,attribution:'&copy; TomTom'}).addTo(map);
      L.tileLayer('https://api.tomtom.com/traffic/map/4/tile/incidents/{z}/{x}/{y}.png?key='+DATA.tomtom,{opacity:.9}).addTo(map);
    }
    function pointIcon(e,c){return L.divIcon({className:'',html:'<div class="pt" style="border-color:'+c+'">'+e+'</div>',iconSize:[26,26],iconAnchor:[13,13]});}
    function truckIcon(c){return L.divIcon({className:'',iconSize:[46,46],iconAnchor:[23,23],html:'<div class="truck-wrap"><div class="truck-halo" style="background:'+c+'"></div><div class="truck-emoji">🚛</div></div>'});}
    function depotIcon(n){return L.divIcon({className:'',iconSize:[40,40],iconAnchor:[20,20],html:'<div class="depot-wrap"><div class="depot-emoji">🚛</div><div class="depot-badge">'+n+'</div></div>'});}
    const allLL=[];
    Object.entries(DATA.routes).forEach(function([nama,r]){
      if(r.coords&&r.coords.length>=2){L.polyline(r.coords,{color:r.color,weight:5,opacity:.85}).addTo(map);r.coords.forEach(c=>allLL.push(c));}
      r.points.forEach(function(p){const e=p.tipe.split(' ')[0];
        L.marker([p.lat,p.lng],{icon:pointIcon(e,r.color)}).addTo(map).bindPopup('<b>'+p.nama+'</b><br><span style="color:'+r.color+'">'+p.tipe+'</span> · '+nama+'<br><br>'+p.ket);
        allLL.push([p.lat,p.lng]);});
    });
    const bg=DATA.bantargebang;
    L.marker([bg.lat,bg.lng],{icon:L.divIcon({className:'',html:'<div class="bg-flag">🚩</div>',iconSize:[30,30],iconAnchor:[15,28]})}).addTo(map).bindPopup('<b>🚩 '+bg.nama+'</b><br>±7.500–8.000 ton/hari.');
    DATA.depots.forEach(function(d){L.marker([d.lat,d.lng],{icon:depotIcon(d.truk)}).addTo(map).bindPopup('<b>🅿️ '+d.nama+'</b><br>🚛 <b>'+d.truk+' truk</b> mangkal<br><br>'+d.info);allLL.push([d.lat,d.lng]);});
    if(allLL.length){map.fitBounds(allLL,{padding:[40,40]});}
    const SPEED=DATA.speed||5;
    function animateTruck(latlngs,color){
      const marker=L.marker(latlngs[0],{icon:truckIcon(color),zIndexOffset:1000}).addTo(map);
      const segs=[];let total=0;
      for(let i=0;i<latlngs.length-1;i++){const a=latlngs[i],b=latlngs[i+1];const d=Math.hypot(b[0]-a[0],b[1]-a[1]);segs.push(d);total+=d;}
      if(total===0)return;
      const dur=Math.max(4000,total*166667/SPEED);
      let s=null;
      function step(ts){if(!s)s=ts;const t=((ts-s)%dur)/dur;let dist=t*total,acc=0,idx=0;
        while(idx<segs.length&&acc+segs[idx]<dist){acc+=segs[idx];idx++;}
        if(idx>=segs.length)idx=segs.length-1;
        const a=latlngs[idx],b=latlngs[idx+1]||latlngs[idx];const st2=segs[idx]?(dist-acc)/segs[idx]:0;
        marker.setLatLng([a[0]+(b[0]-a[0])*st2,a[1]+(b[1]-a[1])*st2]);
        const el=marker.getElement();if(el){const f=el.querySelector('.truck-emoji');if(f){const dx=b[1]-a[1];f.style.transform='translate(-50%,-50%) scaleX('+(dx<0?1:-1)+')';}}
        requestAnimationFrame(step);}
      requestAnimationFrame(step);
    }
    DATA.anim.forEach(function(nama){const r=DATA.routes[nama];
      if(r&&r.coords&&r.coords.length>=2){const pulang=(r.returnCoords&&r.returnCoords.length>=2)?r.returnCoords:[r.coords[r.coords.length-1],r.coords[0]];
        animateTruck(r.coords.concat(pulang),r.color);}});
    </script>
    """
    if wilayah_pilih:
        components.html(ARMADA_HTML.replace("__PAYLOAD__", json.dumps(payload)), height=560, scrolling=False)
        if real_count == len(wilayah_pilih):
            st.success(f"✅ Semua {len(wilayah_pilih)} wilayah pakai rute jalan asli (OSRM).")
        elif real_count > 0:
            st.warning(f"⚠️ {real_count}/{len(wilayah_pilih)} wilayah rute jalan asli, sisanya garis lurus.")
        else:
            st.error("❌ Rute jalan asli gagal — tampil garis lurus. Cek internet / refresh.")
            ce = next((e for e in rute_error.values() if e), None)
            if ce:
                st.caption(f"🔎 Alasan: `{ce}`")
        if truk_animasi and wilayah_truk:
            st.info(f"🚛 Truk di: **{', '.join(wilayah_truk)}**. Pergi lewat TPS → Bantargebang, pulang langsung ke Pool.")

        # ── DETAIL RUTE PER WILAYAH ──
        st.divider()
        st.subheader("📋 Detail Rute per Wilayah")
        det_cols = st.columns(2)
        for i, w in enumerate(wilayah_pilih):
            data_w = RUTE_DATA[w]
            with det_cols[i % 2]:
                with st.expander(f"{w}", expanded=False):
                    st.caption(f"🕐 {data_w['jam_operasi']}")
                    st.caption(f"🚛 {data_w['jenis_truk']}")
                    st.markdown("---")
                    for j, t in enumerate(data_w["urutan"]):
                        st.markdown(f"**#{j+1}** {t['tipe']} — {t['nama']}")
                        st.caption(t["keterangan"])

        # ── TABEL RUTE LENGKAP ──
        st.divider()
        st.subheader("📊 Tabel Rute Lengkap")
        rows = []
        for w in wilayah_pilih:
            for j, t in enumerate(RUTE_DATA[w]["urutan"]):
                rows.append({
                    "Wilayah": w,
                    "Urutan": j + 1,
                    "Tipe": t["tipe"],
                    "Nama Titik": t["nama"],
                    "Jam Operasi": RUTE_DATA[w]["jam_operasi"],
                    "Jenis Truk": RUTE_DATA[w]["jenis_truk"],
                    "Detail": t["keterangan"],
                })
        if rows:
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    else:
        st.info("Pilih minimal 1 wilayah di ⚙️ Pengaturan.")

# ═══════════════════════════════════════════════════════════════
with tab_event:
    st.caption("Pilih tanggal \u2192 lihat event terjadwal hari itu \u2192 generate rute & alokasi truk otomatis.")

    events_all = ES.load_events()
    tgl_tersedia = ES.all_dates()

    st.subheader("1\ufe0f\u20e3 Pilih Tanggal Event")
    tc1, tc2 = st.columns([2, 3])
    default_tgl = dt.date.fromisoformat(tgl_tersedia[0]) if tgl_tersedia else dt.date.today()
    tgl = tc1.date_input("Tanggal", value=default_tgl, key="ev_tanggal")
    tgl_str = tgl.strftime("%Y-%m-%d")
    if tgl_tersedia:
        tc2.caption("Tanggal yang ada event: " + ", ".join(tgl_tersedia))

    events_hari = ES.events_by_date(tgl_str)

    if not events_hari:
        st.info("Tidak ada event terjadwal pada **" + tgl_str + "**. Tambah event dari halaman Event Simulator (tab Simulasi Lonjakan Event \u2192 tombol Simpan ke Jadwal).")
    else:
        st.success("Ada **" + str(len(events_hari)) + " event** pada " + tgl_str + ":")

        opsi = {}
        for e in events_hari:
            key = e["jam"] + " \u2014 " + e["nama"] + " @ " + e.get("lokasi", "-") + " (" + format(e["pengunjung"], ",") + " org)"
            opsi[key] = e
        pilih = st.selectbox("Pilih event untuk di-track:", list(opsi.keys()))
        ev = opsi[pilih]

        st.subheader("2\ufe0f\u20e3 Detail & Prediksi Event")
        d1, d2, d3, d4 = st.columns(4)
        d1.metric("Waktu", ev["tanggal"] + "  " + ev["jam"])
        d2.metric("Pengunjung", format(ev["pengunjung"], ","))
        d3.metric("Prediksi Sampah", "{:.1f} ton".format(ev["volume_ton"]))
        d4.metric("Truk Dibutuhkan", str(ev["truk"]) + " unit")
        st.caption("Lokasi: **" + ev.get("lokasi", "-") + "** (" + ev.get("wilayah", "-") + ") \u00b7 Sumber: " + ev.get("sumber", "-"))

        if st.button("Generate Rute & Track Event", type="primary", use_container_width=True, key="track_event"):
            ev_ll = (ev["lat"], ev["lng"])
            alok, kurang = alokasi_pool(ev_ll, ev["truk"])
            routes = []
            for a in alok:
                p = a["pool"]
                res, _ = osrm_route([(p["lat"], p["lng"]), ev_ll])
                if res:
                    routes.append({"coords": res["coords"], "color": p["warna"], "km": res["km"], "min": res["min"]})
            resbg, _ = osrm_route([ev_ll, (BANTARGEBANG["lat"], BANTARGEBANG["lng"])])
            bg_leg = {"coords": resbg["coords"], "km": resbg["km"], "min": resbg["min"]} if resbg else None
            st.session_state.ev_track = {"ev": ev, "alok": alok, "kurang": kurang, "routes": routes, "bg_leg": bg_leg}

    if st.session_state.get("ev_track"):
        tr = st.session_state.ev_track
        ev = tr["ev"]
        st.subheader("3\ufe0f\u20e3 Alokasi Armada & Rute Track")

        if tr["kurang"] > 0:
            st.error("Truk semua pool tidak cukup! Kekurangan **" + str(tr["kurang"]) + " unit** \u2014 perlu tambahan armada.")
        else:
            st.success("Kebutuhan **" + str(ev["truk"]) + " truk** terpenuhi dari **" + str(len(tr["alok"])) + " pool** terdekat.")

        st.markdown("**Pool yang dikerahkan (urut dari terdekat ke lokasi event):**")
        for i, a in enumerate(tr["alok"]):
            st.markdown("- **" + str(i + 1) + ". " + a["pool"]["nama"] + "** \u2014 kerahkan **" + str(a["truk"]) +
                        " truk** (dari " + str(a["pool"]["truk_ready"]) + " siap) \u00b7 \u00b1" +
                        "{:.1f}".format(a["jarak"]) + " km ke event")

        if tr["routes"]:
            maxleg = max(tr["routes"], key=lambda r: r["km"])
            total_km = maxleg["km"] + (tr["bg_leg"]["km"] if tr["bg_leg"] else 0)
            total_min = maxleg["min"] + (tr["bg_leg"]["min"] if tr["bg_leg"] else 0)
            t1, t2, t3 = st.columns(3)
            t1.metric("Jarak (Pool->Event->BG)", "{:.1f} km".format(total_km))
            t2.metric("Estimasi Waktu", fmt_waktu(total_min))
            t3.metric("Pool Dikerahkan", str(len(tr["alok"])))

        markers = [{"lat": ev["lat"], "lng": ev["lng"], "emoji": "\U0001f3aa",
                    "popup": "<b>" + ev["nama"] + "</b><br>" + ev["tanggal"] + " " + ev["jam"] + "<br>" +
                             format(ev["pengunjung"], ",") + " pengunjung<br>" +
                             "{:.1f}".format(ev["volume_ton"]) + " ton \u00b7 " + str(ev["truk"]) + " truk"}]
        for a in tr["alok"]:
            p = a["pool"]
            markers.append({"lat": p["lat"], "lng": p["lng"], "emoji": "\U0001f17f\ufe0f",
                            "popup": "<b>" + p["nama"] + "</b><br>Kerahkan <b>" + str(a["truk"]) + " truk</b>"})
        markers.append({"lat": BANTARGEBANG["lat"], "lng": BANTARGEBANG["lng"], "emoji": "\U0001f6a9", "popup": "<b>TPST Bantargebang</b>"})

        ev_routes = [{"coords": r["coords"], "color": r["color"]} for r in tr["routes"]]
        if tr["bg_leg"]:
            ev_routes.append({"coords": tr["bg_leg"]["coords"], "color": "#374151"})
        ev_payload = {"routes": ev_routes, "markers": markers, "tomtom": TOMTOM_API_KEY if api_key_valid else ""}

        EVENT_HTML = """
        <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>
        <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
        <style>#evmap{height:520px;width:100%;border-radius:12px;}
        .em{font-size:30px;filter:drop-shadow(0 2px 3px rgba(0,0,0,.5));}
        .leaflet-popup-content{font-family:sans-serif;}</style>
        <div id="evmap"></div>
        <script>
        const D=__PAYLOAD__;
        const map=L.map('evmap').setView([-6.23,106.87],11);
        L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png',{attribution:'&copy; CARTO',maxZoom:19}).addTo(map);
        if(D.tomtom){L.tileLayer('https://api.tomtom.com/traffic/map/4/tile/flow/relative0/{z}/{x}/{y}.png?key='+D.tomtom,{opacity:.65}).addTo(map);}
        const allLL=[];
        D.routes.forEach(function(r){if(r.coords&&r.coords.length>=2){L.polyline(r.coords,{color:r.color,weight:6,opacity:.9}).addTo(map);r.coords.forEach(c=>allLL.push(c));}});
        D.markers.forEach(function(m){L.marker([m.lat,m.lng],{icon:L.divIcon({className:'',html:'<div class="em">'+m.emoji+'</div>',iconSize:[30,30],iconAnchor:[15,28]})}).addTo(map).bindPopup(m.popup);allLL.push([m.lat,m.lng]);});
        if(allLL.length)map.fitBounds(allLL,{padding:[50,50]});
        </script>
        """
        components.html(EVENT_HTML.replace("__PAYLOAD__", json.dumps(ev_payload)), height=540, scrolling=False)
        st.caption("Garis warna = rute tiap pool -> event \u00b7 garis abu = event -> Bantargebang")

        if st.button("Reset Track", key="reset_track"):
            st.session_state.pop("ev_track", None)
            st.rerun()