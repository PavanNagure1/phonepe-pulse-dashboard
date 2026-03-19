"""
Deep Insights Page — Advanced analytics, correlations, forecasting, comparisons
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
import sys, os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from data_loader import (
    get_agg_transactions, get_agg_transactions_state,
    get_agg_users_state, get_map_transactions, get_map_users
)

st.set_page_config(page_title="Insights | PhonePe Pulse", page_icon="🔍", layout="wide")

st.markdown("""
<style>
    [data-testid="stAppViewContainer"] { background: #0f0f1a; }
    [data-testid="stSidebar"] { background: #1a1a2e; }
    h1, h2, h3 { color: #e0aaff !important; }
    .section-title {
        font-size: 1.3rem; font-weight: 600; color: #e0aaff;
        margin: 20px 0 10px 0; border-left: 4px solid #7b2ff7; padding-left: 10px;
    }
    .insight-box {
        background: linear-gradient(135deg, #1a1a2e, #16213e);
        border: 1px solid #5a189a; border-radius: 10px;
        padding: 15px; margin: 8px 0;
    }
</style>
""", unsafe_allow_html=True)

COLORS = ["#7b2ff7", "#c77dff", "#56cfe1", "#ff6b6b", "#ffd166", "#06d6a0"]

@st.cache_data
def load():
    return (
        get_agg_transactions(),
        get_agg_transactions_state(),
        get_agg_users_state(),
        get_map_transactions(),
        get_map_users(),
    )

agg_txn, agg_txn_state, agg_usr_state, map_txn, map_usr = load()

st.markdown("# 🔍 Deep Insights")
st.markdown("Advanced analytics — correlations, state comparisons, growth forecasting, and more.")
st.markdown("---")

insight_tab = st.tabs([
    "📊 State Comparison",
    "📉 Growth Forecast",
    "🔗 Correlation Analysis",
    "🏅 Rankings",
    "📆 Seasonal Patterns"
])

# ─── Tab 1: State Comparison ──────────────────────────────────────────────────
with insight_tab[0]:
    st.markdown('<div class="section-title">Compare Any Two States</div>', unsafe_allow_html=True)

    states = sorted(agg_txn_state["state"].unique())
    col1, col2 = st.columns(2)
    with col1:
        state_a = st.selectbox("State A", states, index=0)
    with col2:
        state_b = st.selectbox("State B", states, index=1)

    def get_state_trend(state):
        df = agg_txn_state[agg_txn_state["state"] == state].groupby(["year", "quarter"]).agg(
            count=("count", "sum"), amount=("amount", "sum")
        ).reset_index()
        df["period"] = df["year"].astype(str) + " Q" + df["quarter"].astype(str)
        return df

    sa = get_state_trend(state_a)
    sb = get_state_trend(state_b)

    fig_cmp = go.Figure()
    fig_cmp.add_trace(go.Scatter(x=sa["period"], y=sa["amount"], name=state_a,
                                  mode="lines+markers", line=dict(color="#7b2ff7", width=3)))
    fig_cmp.add_trace(go.Scatter(x=sb["period"], y=sb["amount"], name=state_b,
                                  mode="lines+markers", line=dict(color="#56cfe1", width=3)))
    fig_cmp.update_layout(
        title=f"{state_a} vs {state_b} — Transaction Amount",
        paper_bgcolor="#0f0f1a", plot_bgcolor="#0f0f1a",
        title_font_color="#e0aaff", template="plotly_dark",
        xaxis_tickangle=-45, legend=dict(font=dict(color="#c77dff"))
    )
    st.plotly_chart(fig_cmp, use_container_width=True)

    # Side-by-side KPIs
    c1, c2 = st.columns(2)
    with c1:
        st.metric(f"{state_a} — Total Amount", f"₹{sa['amount'].sum()/1e9:.2f}B")
        st.metric(f"{state_a} — Total Count", f"{sa['count'].sum()/1e6:.1f}M")
    with c2:
        st.metric(f"{state_b} — Total Amount", f"₹{sb['amount'].sum()/1e9:.2f}B")
        st.metric(f"{state_b} — Total Count", f"{sb['count'].sum()/1e6:.1f}M")

# ─── Tab 2: Growth Forecast ───────────────────────────────────────────────────
with insight_tab[1]:
    st.markdown('<div class="section-title">📉 Simple Growth Forecast (Linear Trend)</div>', unsafe_allow_html=True)
    st.caption("Uses linear regression on historical data to project future quarters.")

    national = agg_txn.groupby(["year", "quarter"]).agg(
        count=("count", "sum"), amount=("amount", "sum")
    ).reset_index().sort_values(["year", "quarter"])
    national["t"] = range(len(national))
    national["period"] = national["year"].astype(str) + " Q" + national["quarter"].astype(str)

    forecast_metric = st.radio("Forecast Metric", ["Transaction Count", "Transaction Amount"], horizontal=True)
    col = "count" if forecast_metric == "Transaction Count" else "amount"
    n_future = st.slider("Quarters to Forecast", 2, 8, 4)

    # Linear regression
    x = national["t"].values
    y = national[col].values
    coeffs = np.polyfit(x, y, 1)
    poly = np.poly1d(coeffs)

    future_t = np.arange(len(national), len(national) + n_future)
    future_vals = poly(future_t)

    # Build future period labels
    last_year = national["year"].iloc[-1]
    last_q = national["quarter"].iloc[-1]
    future_periods = []
    y, q = last_year, last_q
    for _ in range(n_future):
        q += 1
        if q > 4:
            q = 1
            y += 1
        future_periods.append(f"{y} Q{q}")

    fig_fc = go.Figure()
    fig_fc.add_trace(go.Scatter(
        x=national["period"], y=national[col],
        name="Historical", mode="lines+markers",
        line=dict(color="#7b2ff7", width=3)
    ))
    fig_fc.add_trace(go.Scatter(
        x=national["period"], y=poly(national["t"]),
        name="Trend Line", mode="lines",
        line=dict(color="#c77dff", width=2, dash="dot")
    ))
    fig_fc.add_trace(go.Scatter(
        x=future_periods, y=future_vals,
        name="Forecast", mode="lines+markers",
        line=dict(color="#56cfe1", width=3, dash="dash"),
        marker=dict(symbol="diamond", size=10)
    ))
    fig_fc.update_layout(
        title=f"{forecast_metric} Forecast — Next {n_future} Quarters",
        paper_bgcolor="#0f0f1a", plot_bgcolor="#0f0f1a",
        title_font_color="#e0aaff", template="plotly_dark",
        xaxis_tickangle=-45, legend=dict(font=dict(color="#c77dff"))
    )
    st.plotly_chart(fig_fc, use_container_width=True)

    st.markdown("**Forecasted Values:**")
    fc_df = pd.DataFrame({"Period": future_periods, forecast_metric: future_vals.astype(int)})
    st.dataframe(fc_df, use_container_width=True, hide_index=True)

# ─── Tab 3: Correlation ───────────────────────────────────────────────────────
with insight_tab[2]:
    st.markdown('<div class="section-title">🔗 Transactions vs Users Correlation</div>', unsafe_allow_html=True)

    txn_state_agg = agg_txn_state.groupby("state").agg(
        total_txn_count=("count", "sum"),
        total_txn_amount=("amount", "sum")
    ).reset_index()

    usr_state_agg = agg_usr_state.groupby("state").agg(
        total_users=("registered_users", "sum"),
        total_opens=("app_opens", "sum")
    ).reset_index()

    merged = txn_state_agg.merge(usr_state_agg, on="state", how="inner")

    fig_corr = px.scatter(
        merged, x="total_users", y="total_txn_amount",
        size="total_txn_count", text="state",
        color="total_txn_count", color_continuous_scale="Purples",
        title="Registered Users vs Transaction Amount by State",
        template="plotly_dark"
    )
    fig_corr.update_traces(textposition="top center", textfont_size=9)
    fig_corr.update_layout(
        paper_bgcolor="#0f0f1a", plot_bgcolor="#0f0f1a",
        title_font_color="#e0aaff"
    )
    st.plotly_chart(fig_corr, use_container_width=True)

    corr_val = merged["total_users"].corr(merged["total_txn_amount"])
    st.markdown(f'<div class="insight-box">📊 Pearson Correlation (Users vs Amount): <b style="color:#c77dff">{corr_val:.3f}</b></div>', unsafe_allow_html=True)

    # Correlation heatmap
    st.markdown('<div class="section-title">Correlation Matrix</div>', unsafe_allow_html=True)
    corr_matrix = merged[["total_txn_count", "total_txn_amount", "total_users", "total_opens"]].corr()
    fig_heatmap = px.imshow(
        corr_matrix, text_auto=True, color_continuous_scale="Purples",
        title="Feature Correlation Matrix", template="plotly_dark"
    )
    fig_heatmap.update_layout(paper_bgcolor="#0f0f1a", title_font_color="#e0aaff")
    st.plotly_chart(fig_heatmap, use_container_width=True)

# ─── Tab 4: Rankings ──────────────────────────────────────────────────────────
with insight_tab[3]:
    st.markdown('<div class="section-title">🏅 State Rankings Over Time</div>', unsafe_allow_html=True)

    rank_year = st.selectbox("Select Year", sorted(agg_txn_state["year"].unique(), reverse=True))
    rank_quarter = st.selectbox("Select Quarter", [1, 2, 3, 4])

    rank_data = agg_txn_state[
        (agg_txn_state["year"] == rank_year) &
        (agg_txn_state["quarter"] == rank_quarter)
    ].groupby("state").agg(
        total_count=("count", "sum"),
        total_amount=("amount", "sum")
    ).reset_index().sort_values("total_amount", ascending=False).reset_index(drop=True)
    rank_data.index += 1
    rank_data.index.name = "Rank"

    rank_data["total_amount_fmt"] = rank_data["total_amount"].apply(lambda x: f"₹{x/1e9:.2f}B")
    rank_data["total_count_fmt"] = rank_data["total_count"].apply(lambda x: f"{x/1e6:.2f}M")

    st.dataframe(
        rank_data[["state", "total_amount_fmt", "total_count_fmt"]].rename(columns={
            "state": "State",
            "total_amount_fmt": "Transaction Amount",
            "total_count_fmt": "Transaction Count"
        }),
        use_container_width=True
    )

    fig_rank = px.bar(rank_data.head(15), x="state", y="total_amount",
                       color="total_count", color_continuous_scale="Purples",
                       title=f"State Rankings — {rank_year} Q{rank_quarter}",
                       template="plotly_dark")
    fig_rank.update_layout(
        paper_bgcolor="#0f0f1a", plot_bgcolor="#0f0f1a",
        title_font_color="#e0aaff", xaxis_tickangle=-30
    )
    st.plotly_chart(fig_rank, use_container_width=True)

# ─── Tab 5: Seasonal Patterns ─────────────────────────────────────────────────
with insight_tab[4]:
    st.markdown('<div class="section-title">📆 Seasonal Patterns by Quarter</div>', unsafe_allow_html=True)

    seasonal = agg_txn.groupby("quarter").agg(
        avg_count=("count", "mean"),
        avg_amount=("amount", "mean"),
        total_count=("count", "sum"),
        total_amount=("amount", "sum")
    ).reset_index()
    seasonal["quarter_label"] = seasonal["quarter"].map({1: "Q1 (Jan-Mar)", 2: "Q2 (Apr-Jun)",
                                                          3: "Q3 (Jul-Sep)", 4: "Q4 (Oct-Dec)"})

    c1, c2 = st.columns(2)
    with c1:
        fig_s1 = px.bar(seasonal, x="quarter_label", y="avg_count",
                         title="Avg Transaction Count by Quarter",
                         color="avg_count", color_continuous_scale="Purples",
                         template="plotly_dark")
        fig_s1.update_layout(paper_bgcolor="#0f0f1a", plot_bgcolor="#0f0f1a",
                              title_font_color="#e0aaff", coloraxis_showscale=False)
        st.plotly_chart(fig_s1, use_container_width=True)

    with c2:
        fig_s2 = px.bar(seasonal, x="quarter_label", y="avg_amount",
                         title="Avg Transaction Amount by Quarter (₹)",
                         color="avg_amount", color_continuous_scale="Blues",
                         template="plotly_dark")
        fig_s2.update_layout(paper_bgcolor="#0f0f1a", plot_bgcolor="#0f0f1a",
                              title_font_color="#e0aaff", coloraxis_showscale=False)
        st.plotly_chart(fig_s2, use_container_width=True)

    # Polar chart for seasonality
    fig_polar = px.line_polar(seasonal, r="avg_amount", theta="quarter_label",
                               line_close=True, title="Seasonal Transaction Pattern (Polar)",
                               color_discrete_sequence=["#7b2ff7"],
                               template="plotly_dark")
    fig_polar.update_traces(fill="toself", fillcolor="rgba(123,47,247,0.2)")
    fig_polar.update_layout(paper_bgcolor="#0f0f1a", title_font_color="#e0aaff")
    st.plotly_chart(fig_polar, use_container_width=True)

    # Year-wise quarterly breakdown
    st.markdown('<div class="section-title">Year × Quarter Breakdown</div>', unsafe_allow_html=True)
    yq = agg_txn.groupby(["year", "quarter"]).agg(amount=("amount", "sum")).reset_index()
    fig_yq = px.bar(yq, x="year", y="amount", color=yq["quarter"].astype(str),
                     barmode="group", title="Transaction Amount by Year and Quarter",
                     color_discrete_sequence=COLORS, template="plotly_dark")
    fig_yq.update_layout(
        paper_bgcolor="#0f0f1a", plot_bgcolor="#0f0f1a",
        title_font_color="#e0aaff", legend_title="Quarter",
        legend=dict(font=dict(color="#c77dff"))
    )
    st.plotly_chart(fig_yq, use_container_width=True)
