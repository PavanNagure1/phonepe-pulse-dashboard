"""
Insurance Analytics Page
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import sys, os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from data_loader import get_agg_insurance, get_agg_insurance_state

st.set_page_config(page_title="Insurance | PhonePe Pulse", page_icon="🛡️", layout="wide")

st.markdown("""
<style>
    [data-testid="stAppViewContainer"] { background: #0f0f1a; }
    [data-testid="stSidebar"] { background: #1a1a2e; }
    h1, h2, h3 { color: #e0aaff !important; }
    .section-title {
        font-size: 1.3rem; font-weight: 600; color: #e0aaff;
        margin: 20px 0 10px 0; border-left: 4px solid #7b2ff7; padding-left: 10px;
    }
</style>
""", unsafe_allow_html=True)

COLORS = ["#7b2ff7", "#c77dff", "#56cfe1", "#ff6b6b", "#ffd166"]

@st.cache_data
def load():
    return get_agg_insurance(), get_agg_insurance_state()

ins, ins_state = load()

st.markdown("# 🛡️ Insurance Analytics")
st.markdown("PhonePe insurance transaction trends across India.")
st.markdown("---")

if ins.empty:
    st.warning("Insurance data not available in the current dataset.")
    st.stop()

# ─── Filters ─────────────────────────────────────────────────────────────────
col1, col2 = st.columns(2)
with col1:
    years = sorted(ins["year"].unique())
    sel_years = st.select_slider("Year Range", options=years, value=(years[0], years[-1]))
with col2:
    sel_quarters = st.multiselect("Quarters", [1, 2, 3, 4], default=[1, 2, 3, 4])

ins_f = ins[
    (ins["year"] >= sel_years[0]) & (ins["year"] <= sel_years[1]) &
    (ins["quarter"].isin(sel_quarters))
]

# ─── KPIs ─────────────────────────────────────────────────────────────────────
k1, k2, k3 = st.columns(3)
k1.metric("Total Insurance Txns", f"{ins_f['count'].sum()/1e6:.1f}M")
k2.metric("Total Premium Amount", f"₹{ins_f['amount'].sum()/1e9:.2f}B")
k3.metric("Avg Premium", f"₹{ins_f['amount'].sum()/ins_f['count'].sum():.0f}" if ins_f['count'].sum() > 0 else "N/A")

st.markdown("---")

# ─── Trend ────────────────────────────────────────────────────────────────────
st.markdown('<div class="section-title">📈 Insurance Transaction Trend</div>', unsafe_allow_html=True)

ins_f["period"] = ins_f["year"].astype(str) + " Q" + ins_f["quarter"].astype(str)
trend = ins_f.groupby("period").agg(count=("count", "sum"), amount=("amount", "sum")).reset_index()

fig_trend = go.Figure()
fig_trend.add_trace(go.Bar(x=trend["period"], y=trend["count"],
                            name="Transaction Count", marker_color="#7b2ff7"))
fig_trend.add_trace(go.Scatter(x=trend["period"], y=trend["amount"],
                                name="Amount (₹)", mode="lines+markers",
                                line=dict(color="#56cfe1", width=3), yaxis="y2"))
fig_trend.update_layout(
    title="Insurance Transactions Over Time",
    paper_bgcolor="#0f0f1a", plot_bgcolor="#0f0f1a",
    title_font_color="#e0aaff", template="plotly_dark",
    xaxis_tickangle=-45,
    yaxis=dict(title="Count", color="#7b2ff7"),
    yaxis2=dict(title="Amount (₹)", overlaying="y", side="right", color="#56cfe1"),
    legend=dict(font=dict(color="#c77dff"))
)
st.plotly_chart(fig_trend, use_container_width=True)

# ─── Type Breakdown ───────────────────────────────────────────────────────────
st.markdown('<div class="section-title">🗂️ Insurance Type Breakdown</div>', unsafe_allow_html=True)

type_agg = ins_f.groupby("type").agg(count=("count", "sum"), amount=("amount", "sum")).reset_index()

c1, c2 = st.columns(2)
with c1:
    fig_pie = px.pie(type_agg, names="type", values="count",
                     title="Insurance Count by Type",
                     color_discrete_sequence=COLORS, hole=0.4,
                     template="plotly_dark")
    fig_pie.update_layout(paper_bgcolor="#0f0f1a", title_font_color="#e0aaff")
    st.plotly_chart(fig_pie, use_container_width=True)

with c2:
    fig_bar = px.bar(type_agg, x="type", y="amount",
                     title="Insurance Amount by Type (₹)",
                     color="amount", color_continuous_scale="Purples",
                     template="plotly_dark")
    fig_bar.update_layout(
        paper_bgcolor="#0f0f1a", plot_bgcolor="#0f0f1a",
        title_font_color="#e0aaff", coloraxis_showscale=False
    )
    st.plotly_chart(fig_bar, use_container_width=True)

# ─── State-wise Insurance ─────────────────────────────────────────────────────
if not ins_state.empty:
    st.markdown('<div class="section-title">🗺️ State-wise Insurance Distribution</div>', unsafe_allow_html=True)

    ins_state_f = ins_state[
        (ins_state["year"] >= sel_years[0]) & (ins_state["year"] <= sel_years[1]) &
        (ins_state["quarter"].isin(sel_quarters))
    ]
    state_agg = ins_state_f.groupby("state").agg(
        total_count=("count", "sum"),
        total_amount=("amount", "sum")
    ).reset_index()

    fig_map = px.choropleth(
        state_agg,
        geojson="https://gist.githubusercontent.com/jbrobst/56c13bbbf9d97d187fea01ca62ea5112/raw/e388c4cae20aa53cb5090210a42ebb9b765c0a36/india_states.geojson",
        featureidkey="properties.ST_NM",
        locations="state",
        color="total_amount",
        color_continuous_scale="Purples",
        title="Insurance Premium by State",
        template="plotly_dark",
    )
    fig_map.update_geos(fitbounds="locations", visible=False)
    fig_map.update_layout(
        paper_bgcolor="#0f0f1a", geo_bgcolor="#0f0f1a",
        title_font_color="#e0aaff", height=500
    )
    st.plotly_chart(fig_map, use_container_width=True)

    top_ins_states = state_agg.nlargest(15, "total_amount")
    fig_top = px.bar(top_ins_states, x="state", y="total_amount",
                     color="total_count", color_continuous_scale="Purples",
                     title="Top 15 States by Insurance Premium",
                     template="plotly_dark")
    fig_top.update_layout(
        paper_bgcolor="#0f0f1a", plot_bgcolor="#0f0f1a",
        title_font_color="#e0aaff", xaxis_tickangle=-30
    )
    st.plotly_chart(fig_top, use_container_width=True)

with st.expander("📋 View Raw Insurance Data"):
    st.dataframe(ins_f, use_container_width=True, hide_index=True)
    st.download_button("⬇️ Download CSV", ins_f.to_csv(index=False), "phonepe_insurance.csv", "text/csv")
