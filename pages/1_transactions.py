"""
Transactions Deep Dive Page
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import sys, os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from data_loader import get_agg_transactions, get_agg_transactions_state, get_top_transactions

st.set_page_config(page_title="Transactions | PhonePe Pulse", page_icon="💳", layout="wide")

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

COLORS = ["#7b2ff7", "#c77dff", "#56cfe1", "#ff6b6b", "#ffd166", "#06d6a0"]

@st.cache_data
def load():
    return get_agg_transactions(), get_agg_transactions_state(), get_top_transactions()

agg_txn, agg_txn_state, top_txn = load()

st.markdown("# 💳 Transaction Analytics")
st.markdown("Detailed breakdown of PhonePe transaction data across India.")
st.markdown("---")

# ─── Filters ─────────────────────────────────────────────────────────────────
col1, col2, col3 = st.columns(3)
with col1:
    years = sorted(agg_txn["year"].unique())
    sel_years = st.select_slider("Year Range", options=years, value=(years[0], years[-1]))
with col2:
    sel_quarters = st.multiselect("Quarters", [1, 2, 3, 4], default=[1, 2, 3, 4])
with col3:
    txn_types = agg_txn["type"].unique().tolist()
    sel_types = st.multiselect("Transaction Types", txn_types, default=txn_types)

txn_f = agg_txn[
    (agg_txn["year"] >= sel_years[0]) & (agg_txn["year"] <= sel_years[1]) &
    (agg_txn["quarter"].isin(sel_quarters)) &
    (agg_txn["type"].isin(sel_types))
]

# ─── KPIs ─────────────────────────────────────────────────────────────────────
k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Transactions", f"{txn_f['count'].sum()/1e9:.2f}B")
k2.metric("Total Amount", f"₹{txn_f['amount'].sum()/1e12:.2f}T")
k3.metric("Avg Txn Value", f"₹{txn_f['amount'].sum()/txn_f['count'].sum():.0f}" if txn_f['count'].sum() > 0 else "N/A")
k4.metric("Transaction Types", len(sel_types))

st.markdown("---")

# ─── Quarterly Heatmap ────────────────────────────────────────────────────────
st.markdown('<div class="section-title">🔥 Quarterly Transaction Heatmap</div>', unsafe_allow_html=True)

heat_data = txn_f.groupby(["year", "quarter"])["count"].sum().reset_index()
heat_pivot = heat_data.pivot(index="year", columns="quarter", values="count").fillna(0)

fig_heat = go.Figure(data=go.Heatmap(
    z=heat_pivot.values,
    x=[f"Q{q}" for q in heat_pivot.columns],
    y=heat_pivot.index.astype(str),
    colorscale="Purples",
    text=[[f"{v/1e6:.1f}M" for v in row] for row in heat_pivot.values],
    texttemplate="%{text}",
    showscale=True,
))
fig_heat.update_layout(
    title="Transaction Count Heatmap (Year × Quarter)",
    paper_bgcolor="#0f0f1a", plot_bgcolor="#0f0f1a",
    title_font_color="#e0aaff", template="plotly_dark",
    xaxis=dict(title="Quarter", color="#c77dff"),
    yaxis=dict(title="Year", color="#c77dff"),
)
st.plotly_chart(fig_heat, use_container_width=True)

# ─── Type Trend ───────────────────────────────────────────────────────────────
st.markdown('<div class="section-title">📈 Transaction Type Trends</div>', unsafe_allow_html=True)

type_trend = txn_f.groupby(["year", "quarter", "type"])["amount"].sum().reset_index()
type_trend["period"] = type_trend["year"].astype(str) + " Q" + type_trend["quarter"].astype(str)

fig_line = px.line(type_trend, x="period", y="amount", color="type",
                   title="Transaction Amount by Type Over Time",
                   color_discrete_sequence=COLORS,
                   markers=True, template="plotly_dark")
fig_line.update_layout(
    paper_bgcolor="#0f0f1a", plot_bgcolor="#0f0f1a",
    title_font_color="#e0aaff", xaxis_tickangle=-45,
    legend=dict(font=dict(color="#c77dff"))
)
st.plotly_chart(fig_line, use_container_width=True)

# ─── State Comparison ─────────────────────────────────────────────────────────
st.markdown('<div class="section-title">🏛️ State-wise Comparison</div>', unsafe_allow_html=True)

state_f = agg_txn_state[
    (agg_txn_state["year"] >= sel_years[0]) & (agg_txn_state["year"] <= sel_years[1]) &
    (agg_txn_state["quarter"].isin(sel_quarters)) &
    (agg_txn_state["type"].isin(sel_types))
]

state_agg = state_f.groupby("state").agg(
    total_count=("count", "sum"),
    total_amount=("amount", "sum")
).reset_index().sort_values("total_amount", ascending=False)

top_n = st.slider("Show Top N States", 5, 36, 15)
state_top = state_agg.head(top_n)

fig_state = px.bar(state_top, x="state", y="total_amount",
                   color="total_count", color_continuous_scale="Purples",
                   title=f"Top {top_n} States by Transaction Amount",
                   template="plotly_dark")
fig_state.update_layout(
    paper_bgcolor="#0f0f1a", plot_bgcolor="#0f0f1a",
    title_font_color="#e0aaff", xaxis_tickangle=-45,
)
st.plotly_chart(fig_state, use_container_width=True)

# ─── Scatter: Count vs Amount ─────────────────────────────────────────────────
st.markdown('<div class="section-title">🔵 Transaction Count vs Amount by State</div>', unsafe_allow_html=True)

fig_scatter = px.scatter(state_agg, x="total_count", y="total_amount",
                          text="state", size="total_count",
                          color="total_amount", color_continuous_scale="Purples",
                          title="Count vs Amount — State Bubble Chart",
                          template="plotly_dark")
fig_scatter.update_traces(textposition="top center", textfont_size=9)
fig_scatter.update_layout(
    paper_bgcolor="#0f0f1a", plot_bgcolor="#0f0f1a",
    title_font_color="#e0aaff"
)
st.plotly_chart(fig_scatter, use_container_width=True)

# ─── Top Districts ────────────────────────────────────────────────────────────
st.markdown('<div class="section-title">📍 Top Districts</div>', unsafe_allow_html=True)

top_dist = top_txn[
    (top_txn["entity_type"] == "district") &
    (top_txn["year"] >= sel_years[0]) & (top_txn["year"] <= sel_years[1]) &
    (top_txn["quarter"].isin(sel_quarters))
]
top_dist_agg = top_dist.groupby("name").agg(
    total_count=("count", "sum"),
    total_amount=("amount", "sum")
).reset_index().nlargest(15, "total_amount")

fig_dist = px.treemap(top_dist_agg, path=["name"], values="total_amount",
                       color="total_count", color_continuous_scale="Purples",
                       title="Top 15 Districts by Transaction Amount",
                       template="plotly_dark")
fig_dist.update_layout(paper_bgcolor="#0f0f1a", title_font_color="#e0aaff")
st.plotly_chart(fig_dist, use_container_width=True)

# ─── Raw Data Table ───────────────────────────────────────────────────────────
with st.expander("📋 View Raw Data"):
    st.dataframe(
        txn_f.sort_values(["year", "quarter"], ascending=False),
        use_container_width=True,
        hide_index=True
    )
    st.download_button(
        "⬇️ Download CSV",
        txn_f.to_csv(index=False),
        "phonepe_transactions.csv",
        "text/csv"
    )
