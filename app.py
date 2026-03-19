"""
PhonePe Pulse Interactive Dashboard — Enhanced Main Page
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
import sys, os

sys.path.insert(0, os.path.dirname(__file__))
from data_loader import (
    clone_or_update_repo,
    get_agg_transactions, get_agg_transactions_state,
    get_agg_users, get_agg_users_state,
    get_map_transactions, get_map_users,
    get_top_transactions, get_top_users,
    get_device_brands, get_agg_insurance, get_agg_insurance_state,
)

# ─── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="PhonePe Pulse Dashboard",
    page_icon="💜",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── CSS ──────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');

* { font-family: 'Inter', sans-serif; }
[data-testid="stAppViewContainer"] { background: #080818; }
[data-testid="stSidebar"] { background: #0d0d1f; border-right: 1px solid #2a1a4e; }
[data-testid="stSidebar"] * { color: #c77dff !important; }

/* Animated gradient header */
.hero-banner {
    background: linear-gradient(135deg, #0d0d1f 0%, #1a0a3e 40%, #0a1a3e 100%);
    border: 1px solid #3a1a6e;
    border-radius: 20px;
    padding: 40px 30px;
    text-align: center;
    margin-bottom: 24px;
    position: relative;
    overflow: hidden;
}
.hero-banner::before {
    content: '';
    position: absolute; top: -50%; left: -50%;
    width: 200%; height: 200%;
    background: radial-gradient(circle, rgba(123,47,247,0.08) 0%, transparent 60%);
    animation: pulse-bg 4s ease-in-out infinite;
}
@keyframes pulse-bg {
    0%, 100% { transform: scale(1); opacity: 0.5; }
    50% { transform: scale(1.1); opacity: 1; }
}
.hero-title {
    font-size: 3rem; font-weight: 700; margin: 0;
    background: linear-gradient(90deg, #7b2ff7, #c77dff, #56cfe1, #c77dff, #7b2ff7);
    background-size: 300% auto;
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    animation: shimmer 4s linear infinite;
}
@keyframes shimmer { to { background-position: 300% center; } }
.hero-sub { color: #9d9db5; font-size: 1.05rem; margin-top: 8px; }
.hero-badge {
    display: inline-block; background: rgba(123,47,247,0.2);
    border: 1px solid #7b2ff7; border-radius: 20px;
    padding: 4px 14px; font-size: 0.78rem; color: #c77dff;
    margin-top: 12px;
}

/* KPI Cards */
.kpi-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin: 20px 0; }
.kpi-card {
    background: linear-gradient(135deg, #0d0d1f, #1a0a3e);
    border: 1px solid #3a1a6e; border-radius: 16px;
    padding: 22px 18px; text-align: center;
    transition: transform 0.2s, border-color 0.2s;
    position: relative; overflow: hidden;
}
.kpi-card:hover { transform: translateY(-4px); border-color: #7b2ff7; }
.kpi-card::after {
    content: ''; position: absolute; bottom: 0; left: 0; right: 0;
    height: 3px; background: linear-gradient(90deg, #7b2ff7, #56cfe1);
}
.kpi-icon { font-size: 1.8rem; margin-bottom: 8px; }
.kpi-value { font-size: 1.9rem; font-weight: 700; color: #e0aaff; line-height: 1; }
.kpi-label { font-size: 0.78rem; color: #7a7a9d; margin-top: 6px; text-transform: uppercase; letter-spacing: 0.05em; }
.kpi-delta { font-size: 0.82rem; color: #06d6a0; margin-top: 5px; font-weight: 600; }
.kpi-delta.neg { color: #ff6b6b; }

/* Section titles */
.sec-title {
    font-size: 1.15rem; font-weight: 600; color: #e0aaff;
    margin: 28px 0 12px; padding: 8px 14px;
    background: linear-gradient(90deg, rgba(123,47,247,0.15), transparent);
    border-left: 4px solid #7b2ff7; border-radius: 0 8px 8px 0;
}

/* Live ticker */
.ticker-wrap {
    background: #0d0d1f; border: 1px solid #2a1a4e;
    border-radius: 10px; padding: 10px 16px;
    display: flex; gap: 30px; overflow: hidden;
    margin-bottom: 20px;
}
.ticker-item { display: flex; align-items: center; gap: 8px; white-space: nowrap; }
.ticker-dot { width: 8px; height: 8px; border-radius: 50%; background: #06d6a0; animation: blink 1.5s infinite; }
@keyframes blink { 0%,100%{opacity:1} 50%{opacity:0.3} }
.ticker-text { color: #9d9db5; font-size: 0.82rem; }
.ticker-val { color: #c77dff; font-weight: 600; font-size: 0.82rem; }

/* Filter bar */
.filter-bar {
    background: #0d0d1f; border: 1px solid #2a1a4e;
    border-radius: 12px; padding: 16px 20px; margin-bottom: 20px;
}

/* Insight pill */
.insight-pill {
    display: inline-block; background: rgba(86,207,225,0.1);
    border: 1px solid #56cfe1; border-radius: 20px;
    padding: 5px 14px; font-size: 0.8rem; color: #56cfe1;
    margin: 4px;
}

h1,h2,h3 { color: #e0aaff !important; }
div[data-testid="metric-container"] {
    background: #0d0d1f; border: 1px solid #2a1a4e; border-radius: 10px; padding: 14px;
}
.stTabs [data-baseweb="tab"] { color: #9d9db5 !important; }
.stTabs [aria-selected="true"] { color: #c77dff !important; border-bottom-color: #7b2ff7 !important; }
</style>
""", unsafe_allow_html=True)

PURPLE = "#7b2ff7"
CYAN   = "#56cfe1"
COLORS = ["#7b2ff7","#c77dff","#56cfe1","#ff6b6b","#ffd166","#06d6a0","#f72585","#4cc9f0"]
DARK_BG = "#080818"
CARD_BG = "#0d0d1f"

# ─── Data Loading ─────────────────────────────────────────────────────────────
@st.cache_data(show_spinner="Syncing PhonePe Pulse data from GitHub...")
def load_all_data():
    clone_or_update_repo()
    return {
        "agg_txn":        get_agg_transactions(),
        "agg_txn_state":  get_agg_transactions_state(),
        "agg_usr":        get_agg_users(),
        "agg_usr_state":  get_agg_users_state(),
        "map_txn":        get_map_transactions(),
        "map_usr":        get_map_users(),
        "top_txn":        get_top_transactions(),
        "top_usr":        get_top_users(),
        "devices":        get_device_brands(),
        "insurance":      get_agg_insurance(),
        "insurance_state":get_agg_insurance_state(),
    }

# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 💜 PhonePe Pulse")
    st.markdown("---")
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()
    st.markdown("---")
    st.markdown("**Navigation**")
    st.page_link("app.py",                    label="🏠 Overview")
    st.page_link("pages/1_transactions.py",   label="💳 Transactions")
    st.page_link("pages/2_users.py",          label="👥 Users & Devices")
    st.page_link("pages/3_insurance.py",      label="🛡️ Insurance")
    st.page_link("pages/4_insights.py",       label="🔍 Deep Insights")
    st.markdown("---")
    st.caption("Data: [PhonePe/pulse](https://github.com/PhonePe/pulse) · CDLA-2.0")

# ─── Load ─────────────────────────────────────────────────────────────────────
with st.spinner("Loading data..."):
    data = load_all_data()

agg_txn  = data["agg_txn"]
agg_usr  = data["agg_usr"]
map_txn  = data["map_txn"]
map_usr  = data["map_usr"]
top_txn  = data["top_txn"]
devices  = data["devices"]

# ─── Hero Banner ──────────────────────────────────────────────────────────────
latest_year = int(agg_txn["year"].max())
latest_q    = int(agg_txn[agg_txn["year"] == latest_year]["quarter"].max())

st.markdown(f"""
<div class="hero-banner">
    <div class="hero-title">💜 PhonePe Pulse</div>
    <div class="hero-sub">India's Digital Payments Story — Real-time Interactive Analytics</div>
    <div style="margin-top:14px">
        <span class="hero-badge">📅 Data up to {latest_year} Q{latest_q}</span>
        <span class="hero-badge" style="margin-left:8px">🇮🇳 All States & UTs</span>
        <span class="hero-badge" style="margin-left:8px">⚡ Live from GitHub</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ─── Live Ticker ──────────────────────────────────────────────────────────────
latest_txn = agg_txn[(agg_txn["year"] == latest_year) & (agg_txn["quarter"] == latest_q)]
latest_usr = agg_usr[(agg_usr["year"] == latest_year) & (agg_usr["quarter"] == latest_q)]

t_count  = latest_txn["count"].sum()
t_amount = latest_txn["amount"].sum()
u_reg    = latest_usr["registered_users"].max() if not latest_usr.empty else 0
u_opens  = latest_usr["app_opens"].sum() if not latest_usr.empty else 0

st.markdown(f"""
<div class="ticker-wrap">
    <div class="ticker-item">
        <div class="ticker-dot"></div>
        <span class="ticker-text">Latest Quarter ({latest_year} Q{latest_q})</span>
    </div>
    <div class="ticker-item">
        <span class="ticker-text">Transactions:</span>
        <span class="ticker-val">{t_count/1e6:.1f}M</span>
    </div>
    <div class="ticker-item">
        <span class="ticker-text">Volume:</span>
        <span class="ticker-val">₹{t_amount/1e9:.1f}B</span>
    </div>
    <div class="ticker-item">
        <span class="ticker-text">Registered Users:</span>
        <span class="ticker-val">{u_reg/1e6:.1f}M</span>
    </div>
    <div class="ticker-item">
        <span class="ticker-text">App Opens:</span>
        <span class="ticker-val">{u_opens/1e6:.0f}M</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ─── Global Filters ───────────────────────────────────────────────────────────
st.markdown('<div class="filter-bar">', unsafe_allow_html=True)
fc1, fc2, fc3 = st.columns([2, 1, 1])
with fc1:
    years = sorted(agg_txn["year"].unique())
    sel_years = st.select_slider("📅 Year Range", options=years, value=(years[0], years[-1]))
with fc2:
    sel_quarters = st.multiselect("🗓️ Quarters", [1,2,3,4], default=[1,2,3,4],
                                   format_func=lambda q: f"Q{q}")
with fc3:
    txn_types = sorted(agg_txn["type"].unique())
    sel_types = st.multiselect("💳 Payment Types", txn_types, default=txn_types)
st.markdown('</div>', unsafe_allow_html=True)

if not sel_quarters:
    st.warning("Please select at least one quarter.")
    st.stop()

# Apply filters
txn_f = agg_txn[
    (agg_txn["year"] >= sel_years[0]) & (agg_txn["year"] <= sel_years[1]) &
    (agg_txn["quarter"].isin(sel_quarters)) &
    (agg_txn["type"].isin(sel_types if sel_types else txn_types))
]
usr_f = agg_usr[
    (agg_usr["year"] >= sel_years[0]) & (agg_usr["year"] <= sel_years[1]) &
    (agg_usr["quarter"].isin(sel_quarters))
]
map_f = map_txn[
    (map_txn["year"] >= sel_years[0]) & (map_txn["year"] <= sel_years[1]) &
    (map_txn["quarter"].isin(sel_quarters))
]

# ─── KPI Cards with delta ─────────────────────────────────────────────────────
total_count  = txn_f["count"].sum()
total_amount = txn_f["amount"].sum()
total_users  = usr_f["registered_users"].max() if not usr_f.empty else 0
total_opens  = usr_f["app_opens"].sum()

# Compute YoY delta for latest year vs previous
def yoy_delta(df, col, yr):
    cur  = df[df["year"] == yr][col].sum()
    prev = df[df["year"] == yr - 1][col].sum()
    return ((cur - prev) / prev * 100) if prev > 0 else 0

delta_count  = yoy_delta(agg_txn, "count",  latest_year)
delta_amount = yoy_delta(agg_txn, "amount", latest_year)
delta_users  = yoy_delta(agg_usr, "registered_users", latest_year)
delta_opens  = yoy_delta(agg_usr, "app_opens", latest_year)

def delta_html(val):
    arrow = "▲" if val >= 0 else "▼"
    cls   = "" if val >= 0 else "neg"
    return f'<div class="kpi-delta {cls}">{arrow} {abs(val):.1f}% YoY</div>'

st.markdown(f"""
<div class="kpi-grid">
  <div class="kpi-card">
    <div class="kpi-icon">💳</div>
    <div class="kpi-value">{total_count/1e9:.2f}B</div>
    <div class="kpi-label">Total Transactions</div>
    {delta_html(delta_count)}
  </div>
  <div class="kpi-card">
    <div class="kpi-icon">💰</div>
    <div class="kpi-value">₹{total_amount/1e12:.2f}T</div>
    <div class="kpi-label">Total Amount</div>
    {delta_html(delta_amount)}
  </div>
  <div class="kpi-card">
    <div class="kpi-icon">👥</div>
    <div class="kpi-value">{total_users/1e6:.0f}M</div>
    <div class="kpi-label">Registered Users</div>
    {delta_html(delta_users)}
  </div>
  <div class="kpi-card">
    <div class="kpi-icon">📱</div>
    <div class="kpi-value">{total_opens/1e9:.1f}B</div>
    <div class="kpi-label">App Opens</div>
    {delta_html(delta_opens)}
  </div>
</div>
""", unsafe_allow_html=True)

# ─── Dual-axis Trend Chart ────────────────────────────────────────────────────
st.markdown('<div class="sec-title">📈 Transaction Volume & Value Trend</div>', unsafe_allow_html=True)

trend = txn_f.groupby(["year","quarter"]).agg(
    total_count=("count","sum"), total_amount=("amount","sum")
).reset_index().sort_values(["year","quarter"])
trend["period"] = trend["year"].astype(str) + " Q" + trend["quarter"].astype(str)

fig_trend = make_subplots(specs=[[{"secondary_y": True}]])
fig_trend.add_trace(go.Bar(
    x=trend["period"], y=trend["total_count"],
    name="Transaction Count", marker_color=PURPLE,
    opacity=0.85
), secondary_y=False)
fig_trend.add_trace(go.Scatter(
    x=trend["period"], y=trend["total_amount"],
    name="Amount (₹)", mode="lines+markers",
    line=dict(color=CYAN, width=3),
    marker=dict(size=7, symbol="circle")
), secondary_y=True)
fig_trend.update_layout(
    paper_bgcolor=DARK_BG, plot_bgcolor=CARD_BG,
    title_font_color="#e0aaff", template="plotly_dark",
    xaxis_tickangle=-45, height=420,
    legend=dict(font=dict(color="#c77dff"), bgcolor="rgba(0,0,0,0)"),
    hovermode="x unified",
    xaxis=dict(gridcolor="#1a1a3e"),
    yaxis=dict(gridcolor="#1a1a3e", title="Transaction Count", title_font_color=PURPLE),
    yaxis2=dict(title="Amount (₹)", title_font_color=CYAN),
    margin=dict(l=10, r=10, t=30, b=60),
)
st.plotly_chart(fig_trend, use_container_width=True)

# ─── Payment Type + Users side by side ────────────────────────────────────────
st.markdown('<div class="sec-title">💳 Payment Mix & User Growth</div>', unsafe_allow_html=True)

col_left, col_right = st.columns(2)

type_data = txn_f.groupby("type").agg(count=("count","sum"), amount=("amount","sum")).reset_index()

with col_left:
    fig_donut = px.pie(
        type_data, names="type", values="amount",
        title="Transaction Amount Share by Type",
        color_discrete_sequence=COLORS, hole=0.55,
        template="plotly_dark"
    )
    fig_donut.update_traces(
        textposition="outside", textinfo="percent+label",
        pull=[0.05]*len(type_data),
        hovertemplate="<b>%{label}</b><br>₹%{value:,.0f}<br>%{percent}"
    )
    fig_donut.update_layout(
        paper_bgcolor=DARK_BG, title_font_color="#e0aaff",
        showlegend=False, height=380,
        annotations=[dict(text="Amount<br>Share", x=0.5, y=0.5,
                          font_size=13, font_color="#c77dff", showarrow=False)]
    )
    st.plotly_chart(fig_donut, use_container_width=True)

with col_right:
    usr_trend = usr_f.copy()
    usr_trend["period"] = usr_trend["year"].astype(str) + " Q" + usr_trend["quarter"].astype(str)
    usr_trend = usr_trend.sort_values(["year","quarter"])

    fig_usr = go.Figure()
    fig_usr.add_trace(go.Scatter(
        x=usr_trend["period"], y=usr_trend["registered_users"],
        name="Registered Users", mode="lines+markers",
        line=dict(color=PURPLE, width=3),
        fill="tozeroy", fillcolor="rgba(123,47,247,0.12)"
    ))
    fig_usr.update_layout(
        title="Registered Users Growth",
        paper_bgcolor=DARK_BG, plot_bgcolor=CARD_BG,
        title_font_color="#e0aaff", template="plotly_dark",
        xaxis_tickangle=-45, height=380,
        yaxis=dict(gridcolor="#1a1a3e", title="Users"),
        xaxis=dict(gridcolor="#1a1a3e"),
        margin=dict(l=10, r=10, t=40, b=60),
        hovermode="x unified"
    )
    st.plotly_chart(fig_usr, use_container_width=True)

# ─── India Choropleth Map ─────────────────────────────────────────────────────
st.markdown('<div class="sec-title">🗺️ India Heatmap — State-wise Activity</div>', unsafe_allow_html=True)

map_state = map_f.groupby("state").agg(
    total_count=("count","sum"), total_amount=("amount","sum")
).reset_index()

mc1, mc2 = st.columns([3, 1])
with mc2:
    map_metric = st.radio("Metric", ["Amount (₹)", "Count"], label_visibility="collapsed")
    map_col = "total_amount" if map_metric == "Amount (₹)" else "total_count"
    st.markdown("---")
    # Top 5 states mini-table
    top5 = map_state.nlargest(5, map_col)[["state", map_col]].reset_index(drop=True)
    top5.index += 1
    top5.columns = ["State", map_metric]
    if map_metric == "Amount (₹)":
        top5[map_metric] = top5[map_metric].apply(lambda x: f"₹{x/1e9:.1f}B")
    else:
        top5[map_metric] = top5[map_metric].apply(lambda x: f"{x/1e6:.1f}M")
    st.markdown("**🏆 Top 5 States**")
    st.dataframe(top5, use_container_width=True, hide_index=False)

with mc1:
    fig_map = px.choropleth(
        map_state,
        geojson="https://gist.githubusercontent.com/jbrobst/56c13bbbf9d97d187fea01ca62ea5112/raw/e388c4cae20aa53cb5090210a42ebb9b765c0a36/india_states.geojson",
        featureidkey="properties.ST_NM",
        locations="state",
        color=map_col,
        color_continuous_scale="Purples",
        hover_name="state",
        hover_data={"total_amount": ":,.0f", "total_count": ":,.0f"},
        template="plotly_dark",
    )
    fig_map.update_geos(fitbounds="locations", visible=False)
    fig_map.update_layout(
        paper_bgcolor=DARK_BG, geo_bgcolor=DARK_BG,
        title_font_color="#e0aaff", height=500,
        margin=dict(l=0, r=0, t=10, b=0),
        coloraxis_colorbar=dict(
            title=map_metric, tickfont=dict(color="#c77dff"),
            title_font_color="#c77dff"
        )
    )
    st.plotly_chart(fig_map, use_container_width=True)

# ─── YoY Growth + Quarterly Heatmap ──────────────────────────────────────────
st.markdown('<div class="sec-title">📊 Growth Analysis</div>', unsafe_allow_html=True)

ga1, ga2 = st.columns(2)

with ga1:
    yoy = txn_f.groupby("year").agg(count=("count","sum"), amount=("amount","sum")).reset_index()
    yoy["count_growth"]  = yoy["count"].pct_change()  * 100
    yoy["amount_growth"] = yoy["amount"].pct_change() * 100

    fig_yoy = go.Figure()
    fig_yoy.add_trace(go.Bar(
        x=yoy["year"], y=yoy["count_growth"],
        name="Count Growth %", marker_color=PURPLE, opacity=0.9
    ))
    fig_yoy.add_trace(go.Scatter(
        x=yoy["year"], y=yoy["amount_growth"],
        name="Amount Growth %", mode="lines+markers",
        line=dict(color=CYAN, width=3), marker=dict(size=8)
    ))
    fig_yoy.update_layout(
        title="Year-over-Year Growth (%)",
        paper_bgcolor=DARK_BG, plot_bgcolor=CARD_BG,
        title_font_color="#e0aaff", template="plotly_dark",
        height=360, hovermode="x unified",
        xaxis=dict(gridcolor="#1a1a3e"),
        yaxis=dict(gridcolor="#1a1a3e", title="Growth %"),
        legend=dict(font=dict(color="#c77dff"), bgcolor="rgba(0,0,0,0)"),
        margin=dict(l=10, r=10, t=40, b=20),
    )
    st.plotly_chart(fig_yoy, use_container_width=True)

with ga2:
    heat = txn_f.groupby(["year","quarter"])["amount"].sum().reset_index()
    heat_pivot = heat.pivot(index="year", columns="quarter", values="amount").fillna(0)
    text_vals = [[f"₹{v/1e9:.1f}B" for v in row] for row in heat_pivot.values]

    fig_heat = go.Figure(go.Heatmap(
        z=heat_pivot.values,
        x=[f"Q{q}" for q in heat_pivot.columns],
        y=heat_pivot.index.astype(str),
        colorscale="Purples",
        text=text_vals, texttemplate="%{text}",
        hovertemplate="Year: %{y}<br>Quarter: %{x}<br>Amount: %{text}<extra></extra>",
        showscale=True,
    ))
    fig_heat.update_layout(
        title="Transaction Amount Heatmap (Year × Quarter)",
        paper_bgcolor=DARK_BG, plot_bgcolor=CARD_BG,
        title_font_color="#e0aaff", template="plotly_dark",
        height=360,
        xaxis=dict(title="Quarter", color="#c77dff"),
        yaxis=dict(title="Year", color="#c77dff"),
        margin=dict(l=10, r=10, t=40, b=20),
    )
    st.plotly_chart(fig_heat, use_container_width=True)

# ─── Top States Racing Bar + Device Brands ────────────────────────────────────
st.markdown('<div class="sec-title">🏆 Top States & Device Brands</div>', unsafe_allow_html=True)

tb1, tb2 = st.columns(2)

with tb1:
    top_states = map_state.nlargest(12, "total_amount").sort_values("total_amount")
    fig_states = go.Figure(go.Bar(
        x=top_states["total_amount"],
        y=top_states["state"],
        orientation="h",
        marker=dict(
            color=top_states["total_amount"],
            colorscale="Purples",
            showscale=False,
        ),
        text=[f"₹{v/1e9:.1f}B" for v in top_states["total_amount"]],
        textposition="outside",
        textfont=dict(color="#c77dff", size=11),
        hovertemplate="<b>%{y}</b><br>₹%{x:,.0f}<extra></extra>"
    ))
    fig_states.update_layout(
        title="Top 12 States by Transaction Amount",
        paper_bgcolor=DARK_BG, plot_bgcolor=CARD_BG,
        title_font_color="#e0aaff", template="plotly_dark",
        height=420, xaxis=dict(gridcolor="#1a1a3e"),
        yaxis=dict(gridcolor="#1a1a3e"),
        margin=dict(l=10, r=80, t=40, b=20),
    )
    st.plotly_chart(fig_states, use_container_width=True)

with tb2:
    dev_f = devices[
        (devices["year"] >= sel_years[0]) & (devices["year"] <= sel_years[1]) &
        (devices["quarter"].isin(sel_quarters))
    ]
    if not dev_f.empty:
        dev_agg = dev_f.groupby("brand")["count"].sum().reset_index().nlargest(8, "count")
        fig_dev = px.bar(
            dev_agg.sort_values("count"), x="count", y="brand",
            orientation="h", title="Top Device Brands",
            color="count", color_continuous_scale="Blues",
            template="plotly_dark",
            text=dev_agg.sort_values("count")["count"].apply(lambda x: f"{x/1e6:.1f}M")
        )
        fig_dev.update_traces(textposition="outside", textfont_color="#56cfe1")
        fig_dev.update_layout(
            paper_bgcolor=DARK_BG, plot_bgcolor=CARD_BG,
            title_font_color="#e0aaff", coloraxis_showscale=False,
            height=420, margin=dict(l=10, r=80, t=40, b=20),
            xaxis=dict(gridcolor="#1a1a3e"),
            yaxis=dict(gridcolor="#1a1a3e"),
        )
        st.plotly_chart(fig_dev, use_container_width=True)
    else:
        st.info("Device data not available for selected filters.")

# ─── Auto-generated Insights ──────────────────────────────────────────────────
st.markdown('<div class="sec-title">💡 Auto Insights</div>', unsafe_allow_html=True)

top_state_name   = map_state.nlargest(1, "total_amount")["state"].values[0]
top_type_name    = type_data.nlargest(1, "amount")["type"].values[0]
top_type_share   = type_data.nlargest(1, "amount")["amount"].values[0] / type_data["amount"].sum() * 100
fastest_growth   = yoy.dropna().nlargest(1, "amount_growth")
fg_year          = int(fastest_growth["year"].values[0]) if not fastest_growth.empty else "N/A"
fg_pct           = fastest_growth["amount_growth"].values[0] if not fastest_growth.empty else 0

st.markdown(f"""
<span class="insight-pill">🏆 {top_state_name} leads in transaction volume</span>
<span class="insight-pill">💳 {top_type_name} dominates at {top_type_share:.1f}% of total amount</span>
<span class="insight-pill">🚀 Fastest growth year: {fg_year} (+{fg_pct:.1f}%)</span>
<span class="insight-pill">📅 Latest data: {latest_year} Q{latest_q}</span>
<span class="insight-pill">📊 {len(agg_txn['year'].unique())} years of data available</span>
""", unsafe_allow_html=True)

# ─── Footer ───────────────────────────────────────────────────────────────────
st.markdown("---")
st.caption("Data sourced from [PhonePe/pulse](https://github.com/PhonePe/pulse) · Licensed under CDLA-Permissive-2.0 · Dashboard built with Streamlit & Plotly")
