# ==========================================
# KONFIGURASI & SETUP
# ==========================================

import streamlit as st
import numpy as np
import plotly.graph_objects as go

st.set_page_config(
    page_title="Water Tank Simulation",
    page_icon="💧",
    layout="wide"
)

# ==========================================
# CSS WARNA CUSTOM
# ==========================================

st.markdown("""
<style>

.stApp{
background: linear-gradient(180deg,#fff7cc,#ffe066);
}

h1{
color:#b8860b;
font-weight:800;
}

h2,h3{
color:#cc9900;
}

[data-testid="stSidebar"]{
background: linear-gradient(180deg,#ffe066,#ffd43b);
}

div[data-testid="metric-container"]{
background: linear-gradient(135deg,#fff9c4,#fff176);
border:3px solid #f4b400;
padding:15px;
border-radius:12px;
}

</style>
""",unsafe_allow_html=True)

# ==========================================
# JUDUL
# ==========================================

st.title("💧 Simulasi Sistem Water Tank Asrama")

st.write("""
Simulasi ini memodelkan **sistem pam air pada asrama** menggunakan persamaan diferensial.

Analisis yang dilakukan:

✔ Waktu pengisian tank  
✔ Waktu pengosongan tank  
✔ Profil ketinggian air terhadap waktu  
✔ Pengaruh debit inlet dan outlet  
✔ Penentuan ukuran tank optimal
""")

# ==========================================
# INPUT PARAMETER
# ==========================================

st.sidebar.header("⚙ Parameter Tank")

radius = st.sidebar.slider("Radius Tank (m)",0.5,5.0,1.5)
height = st.sidebar.slider("Tinggi Tank (m)",1.0,10.0,4.0)

qin = st.sidebar.slider("Debit Inlet Qin (m³/s)",0.0,0.1,0.02)
qout = st.sidebar.slider("Debit Outlet Qout (m³/s)",0.0,0.1,0.01)

sim_time = st.sidebar.slider("Durasi Simulasi (detik)",100,5000,1000)

dt = 1

# ==========================================
# MODEL FISIKA
# ==========================================

area = np.pi * radius**2
volume = area * height

# ==========================================
# PERSAMAAN DIFERENSIAL
# ==========================================

def differential_equation(h,qin,qout,area):

    dhdt = (qin - qout) / area
    return dhdt

# ==========================================
# SIMULATOR
# ==========================================

def simulate_tank(qin,qout,height,area,sim_time,dt):

    time = np.arange(0,sim_time,dt)
    h = np.zeros(len(time))

    for i in range(1,len(time)):

        dhdt = differential_equation(h[i-1],qin,qout,area)

        h[i] = h[i-1] + dhdt*dt

        if h[i] > height:
            h[i] = height

        if h[i] < 0:
            h[i] = 0

    return time,h


time,height_profile = simulate_tank(qin,qout,height,area,sim_time,dt)

# ==========================================
# PERHITUNGAN
# ==========================================

fill_time = volume/qin if qin>0 else 0
empty_time = volume/qout if qout>0 else 0

# ==========================================
# METRIC
# ==========================================

st.subheader("📊 Hasil Perhitungan")

col1,col2,col3 = st.columns(3)

with col1:
    st.metric("Volume Tank",f"{round(volume,2)} m³")

with col2:
    st.metric("Waktu Isi",f"{round(fill_time,2)} detik")

with col3:
    st.metric("Waktu Kosong",f"{round(empty_time,2)} detik")

# ==========================================
# GRAFIK PROFIL AIR
# ==========================================

fig = go.Figure()

# tinggi air
fig.add_trace(go.Scatter(
    x=time,
    y=height_profile,
    mode="lines",
    name="Tinggi Air",
    line=dict(color="blue",width=4),
    fill='tozeroy',
    fillcolor="rgba(0,150,255,0.3)"
))

# garis tank max
fig.add_trace(go.Scatter(
    x=[0,sim_time],
    y=[height,height],
    mode="lines",
    name="Batas Tank",
    line=dict(color="orange",dash="dash",width=3)
))

fig.update_layout(
title="Profil Ketinggian Air dalam Tank",
xaxis_title="Waktu (detik)",
yaxis_title="Tinggi Air (m)",
template="plotly_white",
hovermode="x unified"
)

st.plotly_chart(fig,use_container_width=True)

# ==========================================
# ANALISIS SISTEM
# ==========================================

st.subheader("📈 Analisis Sistem")

if qin > qout:
    st.success("Debit masuk > debit keluar → Tank akan TERISI")

elif qin < qout:
    st.error("Debit keluar > debit masuk → Tank akan KOSONG")

else:
    st.info("Debit masuk = debit keluar → Tinggi air STABIL")

# ==========================================
# ANALISIS SENSITIVITAS
# ==========================================

st.subheader("🔬 Analisis Sensitivitas Debit Inlet")

qin_range = np.linspace(0.005,0.05,10)

fig2 = go.Figure()

colors = ["red","orange","green","blue","purple",
          "brown","pink","cyan","magenta","black"]

for i,q in enumerate(qin_range):

    t,h = simulate_tank(q,qout,height,area,sim_time,dt)

    fig2.add_trace(go.Scatter(
        x=t,
        y=h,
        mode='lines',
        name=f"Qin {round(q,3)}",
        line=dict(color=colors[i],width=2)
    ))

fig2.update_layout(
title="Pengaruh Debit Inlet terhadap Tinggi Air",
xaxis_title="Waktu (detik)",
yaxis_title="Tinggi Air (m)",
template="plotly_white"
)

st.plotly_chart(fig2,use_container_width=True)

# ==========================================
# KEBUTUHAN AIR ASRAMA
# ==========================================

st.subheader("🏠 Analisis Kebutuhan Air Asrama")

people = st.number_input("Jumlah Penghuni",50,1000,200)

water_per_person = st.number_input("Kebutuhan Air per Orang (liter/hari)",50,300,150)

total_need = people * water_per_person / 1000

recommended_volume = total_need/2

st.info(f"Total kebutuhan air per hari : {round(total_need,2)} m³")

st.success(f"Rekomendasi kapasitas tank : {round(recommended_volume,2)} m³")

st.markdown("---")

st.caption("Simulasi Water Tank menggunakan Python • Streamlit • Plotly")