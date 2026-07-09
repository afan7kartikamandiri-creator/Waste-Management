import streamlit as st

st.set_page_config(page_title="AI Waste Predictor", page_icon="♻️", layout="wide")

dashboard  = st.Page("dashboard.py",  title="Interactive Dashboard", icon="📊", default=True)
armada     = st.Page("armada.py",     title="Armada Management",     icon="🚛")
cek_cuaca  = st.Page("cek_cuaca.py",  title="Cek Cuaca",             icon="🌤️")
simulator  = st.Page("simulator.py",  title="Event Simulator",       icon="🎛️")
summary    = st.Page("summary.py",    title="Executive Summary",     icon="📑")
map_route  = st.Page("map_route.py",  title="Rute Armada",           icon="🗺️")
event_maps = st.Page("event_maps.py", title="Peta Event",            icon="🎪")

pg = st.navigation([dashboard, armada, cek_cuaca, simulator, summary, map_route, event_maps])
pg.run()