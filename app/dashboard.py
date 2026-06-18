import streamlit as st
import pandas as pd
import requests
import time
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(page_title="SCADA Turbine Monitor", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
    .metric-container { 
        background-color: #23232E; 
        border-radius: 10px; 
        padding: 15px; 
        border-left: 4px solid #4DB6AC; 
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .nlp-container { 
        background-color: #1E1E28; 
        border-radius: 10px; 
        padding: 20px; 
        border-left: 4px solid #90CAF9; 
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
        color: #B0BEC5;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        height: 100%;
        line-height: 1.6;
    }
    .header-text { color: #80CBC4; font-weight: 600; padding-bottom: 10px; }
    div[data-testid="stMetricValue"] { font-size: 1.6rem; color: #F5F5F5; }
    div[data-testid="stMetricDelta"] { font-size: 1rem; }
</style>
""", unsafe_allow_html=True)

st.markdown("<h2 class='header-text'>Wind Turbine SCADA & Predictive Maintenance</h2>", unsafe_allow_html=True)
st.markdown("---")

API_URL = "http://127.0.0.1:8000/predict"


@st.cache_data
def load_data():
    return pd.read_csv("../data/dashboard_sample.csv")


try:
    df = load_data()
except FileNotFoundError:
    st.error("Data not found.")
    st.stop()

if 'is_running' not in st.session_state:
    st.session_state.is_running = False
if 'current_index' not in st.session_state:
    st.session_state.current_index = 0
if 'history' not in st.session_state:
    st.session_state.history = {'preds': [], 'actuals': [], 'theoretical': [], 'wind_speed': [], 'times': []}

col_btn1, col_btn2, col_btn3, _ = st.columns([2, 2, 2, 6])

if not st.session_state.is_running:
    if col_btn1.button("▶ START TELEMETRY", type="primary", use_container_width=True):
        st.session_state.is_running = True
        st.rerun()
    col_btn2.button("⏸ PAUSE", disabled=True, use_container_width=True)
    if col_btn3.button("🔄 RESET", disabled=(st.session_state.current_index == 0), use_container_width=True):
        st.session_state.current_index = 0
        st.session_state.history = {'preds': [], 'actuals': [], 'theoretical': [], 'wind_speed': [], 'times': []}
        st.rerun()
else:
    col_btn1.button("▶ START TELEMETRY", disabled=True, use_container_width=True)
    if col_btn2.button("⏸ PAUSE", type="primary", use_container_width=True):
        st.session_state.is_running = False
        st.rerun()
    col_btn3.button("🔄 RESET", disabled=True, use_container_width=True)

st.write("")

if st.session_state.is_running:
    if st.session_state.current_index < len(df):
        row = df.iloc[st.session_state.current_index]

        payload = {
            "WindSpeed": float(row['WindSpeed']),
            "WindDirection": float(row['WindDirection']),
            "Month": int(row['Month']),
            "Hour": int(row['Hour'])
        }

        try:
            response = requests.post(API_URL, json=payload)
            if response.status_code == 200:
                pred = response.json()["predicted_power_kW"]

                st.session_state.history['preds'].append(pred)
                st.session_state.history['actuals'].append(row['ActivePower'])
                st.session_state.history['theoretical'].append(row['TheoreticalPower'])
                st.session_state.history['wind_speed'].append(row['WindSpeed'])
                st.session_state.history['times'].append(row['DateTime'])

                st.session_state.current_index += 1
            else:
                st.session_state.is_running = False
        except Exception:
            st.session_state.is_running = False
    else:
        st.session_state.is_running = False

if len(st.session_state.history['preds']) > 0:
    idx = st.session_state.current_index - 1
    row = df.iloc[idx]
    pred = st.session_state.history['preds'][-1]
    actual = row['ActivePower']
    theo = row['TheoreticalPower']
    wind = row['WindSpeed']

    if theo > 10:
        efficiency = (actual / theo) * 100
    elif wind > 0.5:
        efficiency = (wind / 3.5) * 85.0
    else:
        efficiency = 0.0
    efficiency = min(max(efficiency, 0), 100)

    t_cols = st.columns(5)
    t_cols[0].metric("Wind Speed (m/s)", f"{wind:.1f}")
    t_cols[1].metric("Wind Direction (°)", f"{row['WindDirection']:.1f}")
    t_cols[2].metric("Actual Power (kW)", f"{actual:.1f}")
    t_cols[3].metric("Theoretical Power", f"{theo:.1f}")
    t_cols[4].metric("AI Expected Power", f"{pred:.1f}", f"{actual - pred:.1f} kW Loss", delta_color="inverse")

    st.write("")
    m_row = st.columns([3, 1])

    times = st.session_state.history['times'][-50:]
    acts = st.session_state.history['actuals'][-50:]
    preds = st.session_state.history['preds'][-50:]
    winds = st.session_state.history['wind_speed'][-50:]

    fig_main = make_subplots(specs=[[{"secondary_y": True}]])
    fig_main.add_trace(
        go.Scatter(x=times, y=acts, mode='lines', name='Actual Yield', line=dict(color='#4DB6AC', width=2.5)),
        secondary_y=False)
    fig_main.add_trace(go.Scatter(x=times, y=preds, mode='lines', name='AI Expected',
                                  line=dict(color='#FFB74D', width=2.5, dash='dot')), secondary_y=False)
    fig_main.add_trace(go.Scatter(x=times, y=winds, mode='lines', name='Wind Speed', fill='tozeroy',
                                  line=dict(color='#90CAF9', width=1), opacity=0.08), secondary_y=True)

    fig_main.update_layout(
        title="Telemetry: Power Output vs. Wind Speed",
        margin=dict(l=20, r=20, t=50, b=20),
        height=380,
        template="plotly_dark",
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    m_row[0].plotly_chart(fig_main, use_container_width=True)

    nlp = "<b>[SCADA DIAGNOSTIC LOG]</b><br><hr style='border-color: #455A64; margin-top: 10px; margin-bottom: 15px;'>"
    if wind < 3.5:
        nlp += "<span style='color: #90CAF9;'><b>STATUS (IDLE):</b> Low wind speed detected. Turbine in standby mode. Aerodynamics not evaluated.</span><br><br>"
    elif efficiency < 70 and wind > 5:
        nlp += "<span style='color: #E57373;'><b>CRITICAL ANOMALY:</b> Severe power loss detected. Actual output is significantly below the theoretical power curve. Inspect gearbox and pitch angles immediately.</span><br><br>"
    elif efficiency < 90 and wind > 5:
        nlp += "<span style='color: #FFB74D;'><b>WARNING:</b> Sub-optimal aerodynamic efficiency. Possible yaw misalignment, blade icing, or sensor degradation.</span><br><br>"
    else:
        nlp += "<span style='color: #81C784;'><b>STATUS (OPTIMAL):</b> Turbine operating within standard parameters. Power curve matches aerodynamic expectations perfectly.</span><br><br>"

    m_row[1].markdown(f"<div class='nlp-container'>{nlp}</div>", unsafe_allow_html=True)

    st.write("")
    b_row = st.columns([2, 1])

    theos = st.session_state.history['theoretical'][-50:]
    fig_scatter = go.Figure()
    fig_scatter.add_trace(go.Scatter(x=winds, y=acts, mode='markers', name='Actual Output',
                                     marker=dict(color='#4DB6AC', size=8, opacity=0.8)))
    fig_scatter.add_trace(go.Scatter(x=winds, y=theos, mode='markers', name='Theoretical Curve',
                                     marker=dict(color='#78909C', size=5, symbol='x', opacity=0.6)))

    fig_scatter.update_layout(
        title="Power Curve Analysis (Last 50 Cycles)",
        xaxis_title="Wind Speed (m/s)",
        yaxis_title="Power (kW)",
        margin=dict(l=20, r=20, t=50, b=20),
        height=300,
        template="plotly_dark",
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)'
    )
    b_row[0].plotly_chart(fig_scatter, use_container_width=True)

    fig_eff = go.Figure(go.Indicator(
        mode="gauge+number",
        value=efficiency,
        title={'text': "Aerodynamic Efficiency (%)", 'font': {'size': 16, 'color': '#CFD8DC'}},
        gauge={
            'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "#455A64"},
            'bar': {'color': "#81C784" if efficiency > 85 else ("#FFB74D" if efficiency > 70 else "#E57373")},
            'bgcolor': "rgba(0,0,0,0)",
            'steps': [
                {'range': [0, 70], 'color': "rgba(229, 115, 115, 0.1)"},
                {'range': [70, 85], 'color': "rgba(255, 183, 77, 0.1)"},
                {'range': [85, 100], 'color': "rgba(129, 199, 132, 0.1)"}
            ]
        }
    ))
    fig_eff.update_layout(height=300, margin=dict(l=30, r=30, t=50, b=20), paper_bgcolor='rgba(0,0,0,0)')
    b_row[1].plotly_chart(fig_eff, use_container_width=True)

else:
    st.info("System Ready. Click START TELEMETRY to begin simulation.")

if st.session_state.is_running:
    time.sleep(1.5)
    st.rerun()