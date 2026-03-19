"""
Users & Device Analytics Page
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import sys, os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from data_loader import get_agg_users, get_agg_users_state, get_device_brands, get_map_users, get_top_users

st.set_page_config(page_title="Users | PhonePe Pulse", page_icon="👥", layout="wide")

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

COLORS = ["#7b2ff7", "#c77dff", "#56cfe1", "#ff6b6b", "#ffd166", "#06d6a0",
          "#f72585", "#4cc9f0", "#4361ee", "#3a0ca3"]

@st.cache_data
def load():
    return (get_agg_users(), get_agg_users_state(),
            get_device_brands(), get_map_users(), get_top_users())

agg_usr, agg_usr_state, devices, map_usr, top_usr = load()

st.markdown("# 👥 User & Device Analytics")
st.markdown("Understand user growth, engagement, and device preferences across India.")
st.markdown("---")

# ─── Filters ─────────────────────────────────────────────────────────────────
col1, col2 = st.columns(2)
with col1:
    years = sorted(agg_usr["year"].unique())
    sel_years = st.select_slider("Year Range", options=years, value=(years[0], years[-1]))
with col2:
    sel_quarters = st.multiselect("Quarters", [1, 2, 3, 4], default=[1, 2, 3, 4])

usr_f = agg_usr[
    (agg_usr["year"] >= sel_years[0]) & (agg_usr["year"] <= sel_years[1]) &
    (agg_usr["quarter"].isin(sel_quarters))
]

# ─── KPIs ─────────────────────────────────────────────────────────────────────
k1, k2, k3 = st.columns(3)
k1.metric("Peak Registered Users", f"{usr_f['registered_users'].max()/1e6:.1f}M")
k2.metric("Total App Opens", f"{usr_f['app_opens'].sum()/1e9:.2f}B")
k3.metric("Avg App Opens/Quarter", f"{usr_f['app_opens'].mean()/1e6:.1f}M")

st.markdown("---")

# ─── User Growth ──────────────────────────────────────────────────────────────
st.markdown('<div class="section-title">📈 User Growth Over Time</div>', unsafe_allow_html=True)

usr_f["period"] = usr_f["year"].astype(str) + " Q" + usr_f["quarter"].astype(str)

fig_growth = go.Figure()
fig_growth.add_trace(go.Scatter(
    x=usr_f["period"], y=usr_f["registered_users"],
    name="Registered Users", mode="lines+markers",
    line=dict(color="#7b2ff7", width=3),
    fill="tozeroy", fillcolor="rgba(123,47,247,0.15)"
))
fig_growth.add_trace(go.Scatter(
    x=usr_f["period"], y=usr_f["app_opens"],
    name="App Opens", mode="lines+markers",
    line=dict(color="#56cfe1", width=3),
    yaxis="y2"
))
fig_growth.update_layout(
    title="Registered Users vs App Opens",
    paper_bgcolor="#0f0f1a", plot_bgcolor="#0f0f1a",
    title_font_color="#e0aaff", template="plotly_dark",
    xaxis_tickangle=-45,
    yaxis=dict(title="Registered Users", color="#7b2ff7"),
    yaxis2=dict(title="App Opens", overlaying="y", side="right", color="#56cfe1"),
    legend=dict(font=dict(color="#c77dff"))
)
st.plotly_chart(fig_growth, use_container_width=True)

# ─── Device Brand Analysis ────────────────────────────────────────────────────
st.markdown('<div class="section-title">📱 Device Brand Distribution</div>', unsafe_allow_html=True)

dev_f = devices[
    (devices["year"] >= sel_years[0]) & (devices["year"] <= sel_years[1]) &
    (devices["quarter"].isin(sel_quarters))
]

if not dev_f.empty:
    dev_agg = dev_f.groupby("brand").agg(total_count=("count", "sum")).reset_index()
    dev_agg = dev_agg.sort_values("total_count", ascending=False)

    top_brands = dev_agg.head(10)
    others = pd.DataFrame([{
        "brand": "Others",
        "total_count": dev_agg.iloc[10:]["total_count"].sum()
    }]) if len(dev_agg) > 10 else pd.DataFrame()

    dev_plot = pd.concat([top_brands, others], ignore_index=True) if not others.empty else top_brands

    c1, c2 = st.columns(2)
    with c1:
        fig_donut = px.pie(dev_plot, names="brand", values="total_count",
                           title="Device Brand Market Share",
                           color_discrete_sequence=COLORS, hole=0.5,
                           template="plotly_dark")
        fig_donut.update_layout(paper_bgcolor="#0f0f1a", title_font_color="#e0aaff")
        st.plotly_chart(fig_donut, use_container_width=True)

    with c2:
        fig_brand_bar = px.bar(top_brands.sort_values("total_count"),
                                x="total_count", y="brand", orientation="h",
                                title="Top 10 Device Brands by Users",
                                color="total_count", color_continuous_scale="Purples",
                                template="plotly_dark")
        fig_brand_bar.update_layout(
            paper_bgcolor="#0f0f1a", plot_bgcolor="#0f0f1a",
            title_font_color="#e0aaff", coloraxis_showscale=False
        )
        st.plotly_chart(fig_brand_bar, use_container_width=True)

    # Brand trend over time
    st.markdown('<div class="section-title">📊 Brand Trend Over Time</div>', unsafe_allow_html=True)
    top_brand_names = top_brands["brand"].tolist()
    sel_brands = st.multiselect("Select Brands", top_brand_names, default=top_brand_names[:5])

    brand_trend = dev_f[dev_f["brand"].isin(sel_brands)].copy()
    brand_trend["period"] = brand_trend["year"].astype(str) + " Q" + brand_trend["quarter"].astype(str)
    brand_trend_agg = brand_trend.groupby(["period", "brand"])["count"].sum().reset_index()

    fig_brand_trend = px.line(brand_trend_agg, x="period", y="count", color="brand",
                               title="Device Brand Usage Trend",
                               color_discrete_sequence=COLORS,
                               markers=True, template="plotly_dark")
    fig_brand_trend.update_layout(
        paper_bgcolor="#0f0f1a", plot_bgcolor="#0f0f1a",
        title_font_color="#e0aaff", xaxis_tickangle=-45,
        legend=dict(font=dict(color="#c77dff"))
    )
    st.plotly_chart(fig_brand_trend, use_container_width=True)
else:
    st.info("Device data not available for selected filters.")

# ─── State-wise Users ─────────────────────────────────────────────────────────
st.markdown('<div class="section-title">🗺️ State-wise User Distribution</div>', unsafe_allow_html=True)

map_f = map_usr[
    (map_usr["year"] >= sel_years[0]) & (map_usr["year"] <= sel_years[1]) &
    (map_usr["quarter"].isin(sel_quarters))
]
map_state = map_f.groupby("state").agg(
    total_users=("registered_users", "sum"),
    total_opens=("app_opens", "sum")
).reset_index()

fig_map = px.choropleth(
    map_state,
    geojson="https://gist.githubusercontent.com/jbrobst/56c13bbbf9d97d187fea01ca62ea5112/raw/e388c4cae20aa53cb5090210a42ebb9b765c0a36/india_states.geojson",
    featureidkey="properties.ST_NM",
    locations="state",
    color="total_users",
    color_continuous_scale="Purples",
    title="Registered Users by State",
    template="plotly_dark",
)
fig_map.update_geos(fitbounds="locations", visible=False)
fig_map.update_layout(
    paper_bgcolor="#0f0f1a", geo_bgcolor="#0f0f1a",
    title_font_color="#e0aaff", height=500
)
st.plotly_chart(fig_map, use_container_width=True)

# ─── Top States by Users ──────────────────────────────────────────────────────
st.markdown('<div class="section-title">🏆 Top States by Registered Users</div>', unsafe_allow_html=True)

top_states = map_state.nlargest(15, "total_users")
fig_top = px.bar(top_states, x="state", y="total_users",
                 color="total_opens", color_continuous_scale="Blues",
                 title="Top 15 States — Users vs App Opens",
                 template="plotly_dark")
fig_top.update_layout(
    paper_bgcolor="#0f0f1a", plot_bgcolor="#0f0f1a",
    title_font_color="#e0aaff", xaxis_tickangle=-30
)
st.plotly_chart(fig_top, use_container_width=True)

# ─── Engagement Rate ──────────────────────────────────────────────────────────
st.markdown('<div class="section-title">💡 App Engagement Rate by State</div>', unsafe_allow_html=True)

map_state["engagement_rate"] = (map_state["total_opens"] / map_state["total_users"]).replace([float("inf")], 0)
fig_eng = px.bar(
    map_state.sort_values("engagement_rate", ascending=False).head(20),
    x="state", y="engagement_rate",
    title="App Opens per Registered User (Top 20 States)",
    color="engagement_rate", color_continuous_scale="Purples",
    template="plotly_dark"
)
fig_eng.update_layout(
    paper_bgcolor="#0f0f1a", plot_bgcolor="#0f0f1a",
    title_font_color="#e0aaff", xaxis_tickangle=-30, coloraxis_showscale=False
)
st.plotly_chart(fig_eng, use_container_width=True)

# ─── Raw Data ─────────────────────────────────────────────────────────────────
with st.expander("📋 View Raw User Data"):
    st.dataframe(usr_f, use_container_width=True, hide_index=True)
    st.download_button("⬇️ Download CSV", usr_f.to_csv(index=False), "phonepe_users.csv", "text/csv")
