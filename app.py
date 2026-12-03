"""
India Payments Pulse  -  a pastel geo dashboard built with Streamlit + Plotly.

Run:   streamlit run app.py
Data:  ./data/*.csv  (create them with:  python clean_data.py)
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils import (CENTROIDS, geo_frame, geo_key_and_names, inr, load_geojson_file,
                   num, pct_change, period_label)

BASE = Path(__file__).parent
DATA = BASE / "data" if (BASE / "data").exists() else BASE
GEO_PATH = DATA / "india_states.geojson"
NAMES = ["aggregated_transaction", "aggregated_user", "map_transaction",
         "map_user", "top_transaction", "top_user"]

# ----------------------------------------------------------------------------
# Page + theme
# ----------------------------------------------------------------------------
st.set_page_config(page_title="India Payments Pulse", page_icon="💜",
                   layout="wide", initial_sidebar_state="expanded")

INK, MUTED, GRID = "#3B3355", "#8A82A6", "#EFE8FB"
COLORWAY = ["#9B8AE0", "#6FCFB1", "#F4A6B8", "#7FB8F0", "#F6C56B", "#C7A4EA", "#8FD3D9", "#F2A98B"]
SCALE = ["#F7F2FF", "#E3D6FC", "#C9B3F7", "#A98BEE", "#8465D9"]
PLOT_CFG = {"displayModeBar": False}

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700&family=Poppins:wght@500;600;700&display=swap');

.stApp { font-family: 'Nunito', sans-serif; color: #3B3355;
  background: radial-gradient(1200px 500px at 85% -10%, #EFE6FF 0%, rgba(239,230,255,0) 60%),
              radial-gradient(900px 500px at -5% 10%, #E1F5EC 0%, rgba(225,245,236,0) 55%),
              #FBF8FF; }
header[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer { visibility: hidden; }
.block-container { padding-top: 1.4rem; max-width: 1400px; }

[data-testid="stSidebar"] { background: linear-gradient(180deg, #F3ECFF 0%, #E9F7F1 100%); border-right: 1px solid #E8DEFB; }
.brand { font-family: 'Poppins', sans-serif; font-weight: 700; font-size: 1.35rem; color: #5A47B5; margin-bottom: .6rem; }
.brand span { color: #3FAE8C; margin-left: 4px; }

.hero { display:flex; justify-content:space-between; align-items:center; gap:20px;
  background: linear-gradient(120deg, #E6DBFF 0%, #FADDEB 55%, #FFE9D6 100%);
  border-radius: 26px; padding: 26px 32px; margin-bottom: 20px;
  box-shadow: 0 10px 30px rgba(155,138,224,.18); }
.hero-sub { font-size:.78rem; letter-spacing:.18em; font-weight:700; color:#7A68C9; }
.hero-title { font-family:'Poppins',sans-serif; font-weight:700; font-size:2.2rem; line-height:1.15; color:#3B3355; }
.hero-text { color:#6B6388; margin-top:4px; font-size:1.02rem; }
.hero-badge { font-family:'Poppins',sans-serif; font-weight:600; font-size:1.25rem; background:rgba(255,255,255,.75);
  padding: 12px 24px; border-radius: 999px; color:#5A47B5; box-shadow: 0 4px 14px rgba(155,138,224,.25); white-space:nowrap; }

.kpi { display:flex; gap:14px; align-items:center; padding:18px 20px; border-radius:22px;
  box-shadow: 0 6px 18px rgba(155,138,224,.14); border:1px solid rgba(255,255,255,.8); height:100%; }
.kpi.lav   { background: linear-gradient(135deg,#F1EBFF,#E2D7FF); }
.kpi.mint  { background: linear-gradient(135deg,#E8F8F1,#D2F0E3); }
.kpi.rose  { background: linear-gradient(135deg,#FFEBF1,#FFD8E5); }
.kpi.sky   { background: linear-gradient(135deg,#E8F3FE,#D3E6FB); }
.kpi.peach { background: linear-gradient(135deg,#FFF0E5,#FFDFC9); }
.kpi-icon { font-size:1.7rem; background:rgba(255,255,255,.7); width:52px; height:52px; border-radius:16px;
  display:flex; align-items:center; justify-content:center; flex-shrink:0; }
.kpi-title { font-size:.8rem; font-weight:700; color:#7B7399; text-transform:uppercase; letter-spacing:.06em; }
.kpi-value { font-family:'Poppins',sans-serif; font-weight:700; font-size:1.45rem; color:#3B3355; line-height:1.25; }
.kpi-sub { font-size:.82rem; color:#7B7399; }
.delta { font-weight:700; margin-right:8px; }
.delta.up { color:#2E9E7B; } .delta.down { color:#D1627A; }
.delta small { font-weight:600; color:#8A82A6; }

.chips { display:flex; flex-wrap:wrap; gap:10px; margin: 16px 0 6px 0; }
.chip { background:#fff; border:1px solid #EEE6FB; border-radius:999px; padding:8px 16px; font-size:.92rem;
  box-shadow: 0 3px 10px rgba(155,138,224,.10); }

div[data-testid="stPlotlyChart"] { background:#fff; border-radius:22px; padding:10px 8px;
  border:1px solid #EEE6FB; box-shadow: 0 6px 20px rgba(155,138,224,.10); }
div[data-testid="stDataFrame"] { border-radius:18px; overflow:hidden; border:1px solid #EEE6FB; }

.stTabs [data-baseweb="tab-list"] { gap:8px; border-bottom:none; }
.stTabs [data-baseweb="tab"] { background:#fff; border-radius:999px; padding:8px 20px; height:auto;
  border:1px solid #EEE6FB; font-weight:700; color:#7B7399; }
.stTabs [aria-selected="true"] { background: linear-gradient(120deg,#CDBDFB,#F8C9DD); color:#3B3355; border-color:transparent; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display:none; }

h1,h2,h3 { font-family:'Poppins',sans-serif !important; color:#3B3355; }
.section-title { font-family:'Poppins',sans-serif; font-weight:600; font-size:1.1rem; margin: 22px 0 8px 2px; color:#3B3355; }
.footer { text-align:center; color:#9A93B5; font-size:.85rem; margin-top:34px; }
</style>
""", unsafe_allow_html=True)


# ----------------------------------------------------------------------------
# Load data
# ----------------------------------------------------------------------------
@st.cache_data(show_spinner="Loading data…")
def load_data():
    out = {}
    for n in NAMES:
        df = pd.read_csv(DATA / f"{n}.csv")
        df["pkey"] = df["year"] * 10 + df["quarter"]
        df["period"] = df["pkey"].map(period_label)
        out[n] = df
    return out


@st.cache_resource(ttl=600)
def get_geojson():
    return load_geojson_file(GEO_PATH)


try:
    D = load_data()
except FileNotFoundError as e:
    st.error(f"Data file not found: {e.filename}\n\nRun `python clean_data.py` first, "
             "or copy the cleaned CSVs into the `data/` folder.")
    st.stop()

agg_tx, agg_user = D["aggregated_transaction"], D["aggregated_user"]
map_tx, map_user = D["map_transaction"], D["map_user"]

periods = sorted(agg_tx["pkey"].unique().tolist())
period_labels = [period_label(k) for k in periods]
all_states = sorted(agg_tx["state"].unique().tolist())


# ----------------------------------------------------------------------------
# Small helpers
# ----------------------------------------------------------------------------
def show(fig):
    try:
        st.plotly_chart(fig, width="stretch", theme=None, config=PLOT_CFG)
    except TypeError:
        st.plotly_chart(fig, use_container_width=True, theme=None, config=PLOT_CFG)


def table(df):
    try:
        st.dataframe(df, width="stretch", hide_index=True)
    except TypeError:
        st.dataframe(df, use_container_width=True, hide_index=True)


def style(fig, title="", h=400, legend=False):
    fig.update_layout(
        height=h, margin=dict(l=14, r=14, t=62 if title else 14, b=12),
        title=dict(text=f"<b>{title}</b>" if title else None, x=0.02, y=0.96,
                   font=dict(family="Poppins, sans-serif", size=16, color=INK)),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Nunito, sans-serif", color=INK, size=13), colorway=COLORWAY,
        showlegend=legend, legend=dict(orientation="h", y=-0.18, x=0, title=None),
        hoverlabel=dict(bgcolor="white", font_size=13, font_family="Nunito, sans-serif"),
    )
    fig.update_xaxes(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID, title=None)
    fig.update_yaxes(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID, title=None)
    return fig


def kpi(title, value, sub="", icon="✨", tone="lav"):
    return (f'<div class="kpi {tone}"><div class="kpi-icon">{icon}</div><div>'
            f'<div class="kpi-title">{title}</div><div class="kpi-value">{value}</div>'
            f'<div class="kpi-sub">{sub}</div></div></div>')


def delta_html(cur, prev, label):
    ch = pct_change(cur, prev)
    if ch is None:
        return ""
    cls, arrow = ("up", "▲") if ch >= 0 else ("down", "▼")
    return f'<span class="delta {cls}">{arrow} {abs(ch):.1f}% <small>{label}</small></span>'


def section(text):
    st.markdown(f'<div class="section-title">{text}</div>', unsafe_allow_html=True)


def india_map(state_df, value_col, metric_label, fmt, title, h=600):
    """Choropleth if a GeoJSON is available, otherwise a bubble map fallback."""
    gj = get_geojson()
    df = state_df.copy()
    if gj:
        key, names = geo_key_and_names(gj)
        frame = geo_frame(df, value_col, names)
        if not frame.empty:
            frame["shown"] = frame["value"].map(fmt)
            fig = px.choropleth(frame, geojson=gj, locations="geo_name",
                                featureidkey=f"properties.{key}", color="value",
                                color_continuous_scale=SCALE, custom_data=["label", "shown"])
            fig.update_traces(marker_line_color="white", marker_line_width=0.8,
                              hovertemplate=f"<b>%{{customdata[0]}}</b><br>{metric_label}: "
                                            "%{customdata[1]}<extra></extra>")
            fig.update_geos(fitbounds="locations", visible=False, bgcolor="rgba(0,0,0,0)")
            lo, hi = float(frame["value"].min()), float(frame["value"].max())
            fig.update_layout(coloraxis_colorbar=dict(
                title=None, thickness=10, len=0.55, tickvals=[lo, hi], ticktext=[fmt(lo), fmt(hi)]))
            return style(fig, title, h)
    # ---- fallback: bubble map (works without any GeoJSON file) ----
    st.info("State-boundary file not found, so a bubble map is shown. Put an India-states GeoJSON at "
            "`data/india_states.geojson` (or allow internet access once) to get the filled map.")
    df["lat"] = df["state"].map(lambda s: CENTROIDS.get(s, (None, None))[0])
    df["lon"] = df["state"].map(lambda s: CENTROIDS.get(s, (None, None))[1])
    df["shown"] = df[value_col].map(fmt)
    fig = px.scatter_geo(df, lat="lat", lon="lon", size=value_col, color=value_col,
                         color_continuous_scale=SCALE, size_max=44, custom_data=["state", "shown"])
    fig.update_traces(marker=dict(line=dict(width=1, color="white"), opacity=0.92),
                      hovertemplate=f"<b>%{{customdata[0]}}</b><br>{metric_label}: "
                                    "%{customdata[1]}<extra></extra>")
    fig.update_geos(scope="asia", lataxis_range=[6, 37.5], lonaxis_range=[67, 98.5], showland=True,
                    landcolor="#F4EEFF", showcountries=True, countrycolor="#D9CCF5", showocean=True,
                    oceancolor="#EAF4FF", bgcolor="rgba(0,0,0,0)", showframe=False)
    lo, hi = float(df[value_col].min()), float(df[value_col].max())
    fig.update_layout(coloraxis_colorbar=dict(title=None, thickness=10, len=0.55,
                                              tickvals=[lo, hi], ticktext=[fmt(lo), fmt(hi)]))
    return style(fig, title, h)


def top_bar(df, label_col, value_col, fmt, title, n=10, h=420):
    d = df.sort_values(value_col, ascending=False).head(n).sort_values(value_col)
    d = d.assign(txt=d[value_col].map(fmt))
    fig = px.bar(d, x=value_col, y=label_col, orientation="h", text="txt",
                 color=value_col, color_continuous_scale=SCALE[1:])
    fig.update_traces(textposition="outside", cliponaxis=False, marker_line_width=0,
                      hovertemplate="%{y}<br>%{text}<extra></extra>")
    fig.update_layout(coloraxis_showscale=False)
    fig.update_xaxes(visible=False)
    fig.update_layout(bargap=0.35)
    return style(fig, title, h)


def trend_fig(df, value_col, fmt, title, selected_pkey, kind="area", h=380):
    t = df.groupby("pkey")[value_col].sum().reset_index().sort_values("pkey")
    t["period"] = t["pkey"].map(period_label)
    if kind == "bar":
        fig = px.bar(t, x="period", y=value_col, color_discrete_sequence=[COLORWAY[0]])
        fig.update_layout(bargap=0.3)
    else:
        fig = px.area(t, x="period", y=value_col, color_discrete_sequence=[COLORWAY[0]])
        fig.update_traces(line=dict(width=3), fillcolor="rgba(155,138,224,0.22)")
    sel = t[t["pkey"] == selected_pkey]
    if not sel.empty:
        fig.add_trace(go.Scatter(x=sel["period"], y=sel[value_col], mode="markers",
                                 marker=dict(size=15, color="#F4A6B8", line=dict(width=3, color="white")),
                                 hovertemplate="%{x}<extra></extra>", showlegend=False))
    fig.update_xaxes(type="category", categoryorder="array", categoryarray=period_labels)
    return style(fig, title, h)


# ----------------------------------------------------------------------------
# Sidebar filters
# ----------------------------------------------------------------------------
with st.sidebar:
    st.markdown('<div class="brand">💜 Pulse<span>Explorer</span></div>', unsafe_allow_html=True)
    years = sorted(int(y) for y in agg_tx["year"].unique())
    year = st.selectbox("Year", years, index=len(years) - 1)
    qs = sorted(int(q) for q in agg_tx.loc[agg_tx["year"] == year, "quarter"].unique())
    quarter = st.selectbox("Quarter", qs, index=len(qs) - 1)
    st.markdown("---")
    st.caption("Pick a period and every tab updates. Maps show state-wise values; "
               "the State Explorer goes down to districts.")

pkey = int(year) * 10 + int(quarter)
idx = periods.index(pkey)
prev_pk = periods[idx - 1] if idx > 0 else None
yoy_pk = pkey - 10 if (pkey - 10) in periods else None


def tx_total(pk):
    d = agg_tx[agg_tx["pkey"] == pk]
    return d["trans_counts"].sum(), d["amount"].sum()


def users_total(pk):
    return map_user.loc[map_user["pkey"] == pk, "registered_user_counts"].sum()


cnt, amt = tx_total(pkey)
users_now = users_total(pkey)

st.markdown(f"""
<div class="hero"><div>
  <div class="hero-sub">DIGITAL PAYMENTS · INDIA · 2018 – 2022</div>
  <div class="hero-title">India Payments Pulse</div>
  <div class="hero-text">See how India pays — state by state, district by district, quarter by quarter.</div>
</div><div class="hero-badge">{period_label(pkey)}</div></div>
""", unsafe_allow_html=True)

tab_tx, tab_us, tab_state, tab_cmp = st.tabs(
    ["💸 Transactions", "👥 Users", "📍 State Explorer", "⚖️ Compare"])

# ============================================================================
# TAB 1 - TRANSACTIONS
# ============================================================================
with tab_tx:
    st_tot = (agg_tx[agg_tx["pkey"] == pkey].groupby("state")[["trans_counts", "amount"]]
              .sum().reset_index())
    lead = st_tot.sort_values("amount", ascending=False).iloc[0]
    prev_cnt, prev_amt = tx_total(prev_pk) if prev_pk else (None, None)
    yoy_cnt, yoy_amt = tx_total(yoy_pk) if yoy_pk else (None, None)
    avg_now = amt / cnt if cnt else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(kpi("Transactions", num(cnt),
                    delta_html(cnt, prev_cnt, "QoQ") + delta_html(cnt, yoy_cnt, "YoY"), "🔁", "lav"),
                unsafe_allow_html=True)
    c2.markdown(kpi("Payment value", inr(amt),
                    delta_html(amt, prev_amt, "QoQ") + delta_html(amt, yoy_amt, "YoY"), "💰", "mint"),
                unsafe_allow_html=True)
    c3.markdown(kpi("Avg. ticket size", f"₹{avg_now:,.0f}", "per transaction", "🧾", "peach"),
                unsafe_allow_html=True)
    c4.markdown(kpi("Leading state", lead["state"],
                    f"{lead['amount'] / st_tot['amount'].sum() * 100:.1f}% of national value", "🏆", "rose"),
                unsafe_allow_html=True)

    cats = (agg_tx[agg_tx["pkey"] == pkey].groupby("trans_type")["amount"].sum()
            .sort_values(ascending=False))
    top3 = st_tot.sort_values("amount", ascending=False).head(3)["amount"].sum() / st_tot["amount"].sum() * 100
    chips = [f"🏆 <b>{lead['state']}</b> leads in payment value",
             f"💳 <b>{cats.index[0]}</b> = {cats.iloc[0] / cats.sum() * 100:.1f}% of value",
             f"🗺️ Top 3 states hold <b>{top3:.1f}%</b> of value"]
    st.markdown('<div class="chips">' + "".join(f'<div class="chip">{c}</div>' for c in chips) + "</div>",
                unsafe_allow_html=True)

    metric = st.radio("Colour the map by", ["Payment value", "Transaction count"],
                      horizontal=True, key="tx_metric")
    col, fmt = ("amount", inr) if metric == "Payment value" else ("trans_counts", num)

    left, right = st.columns([1.35, 1])
    with left:
        show(india_map(st_tot, col, metric, fmt, f"{metric} by state · {period_label(pkey)}"))
    with right:
        cat_df = (agg_tx[agg_tx["pkey"] == pkey].groupby("trans_type")[col].sum().reset_index())
        donut = px.pie(cat_df, names="trans_type", values=col, hole=0.62,
                       color_discrete_sequence=COLORWAY)
        donut.update_traces(textinfo="percent", marker=dict(line=dict(color="white", width=3)),
                            hovertemplate="%{label}<br>%{percent}<extra></extra>")
        show(style(donut, "Payment categories", 290, legend=True))
        show(top_bar(st_tot, "state", col, fmt, "Top 10 states", h=290))

    section("How it has grown")
    a, b = st.columns(2)
    with a:
        show(trend_fig(agg_tx, col, fmt, f"{metric} · national trend", pkey))
    with b:
        mix = agg_tx.groupby(["pkey", "trans_type"])[col].sum().reset_index()
        mix["period"] = mix["pkey"].map(period_label)
        mix = mix.sort_values("pkey")
        fig = px.bar(mix, x="period", y=col, color="trans_type", color_discrete_sequence=COLORWAY)
        fig.update_xaxes(type="category", categoryorder="array", categoryarray=period_labels)
        fig.update_layout(bargap=0.25)
        show(style(fig, "Category mix over time", 380, legend=True))

    section("Top districts")
    md = (map_tx[map_tx["pkey"] == pkey].groupby(["state", "district"])[col].sum().reset_index())
    md["name"] = md["district"] + " (" + md["state"] + ")"
    show(top_bar(md, "name", col, fmt, f"Top 10 districts by {metric.lower()}", h=440))

# ============================================================================
# TAB 2 - USERS
# ============================================================================
with tab_us:
    us = (map_user[map_user["pkey"] == pkey].groupby("state")["registered_user_counts"]
          .sum().reset_index())
    ud = (map_user[map_user["pkey"] == pkey].groupby(["state", "district"])["registered_user_counts"]
          .sum().reset_index())
    ud["name"] = ud["district"] + " (" + ud["state"] + ")"
    top_us = us.sort_values("registered_user_counts", ascending=False).iloc[0]
    top_ud = ud.sort_values("registered_user_counts", ascending=False).iloc[0]
    u_prev = users_total(prev_pk) if prev_pk else None
    u_yoy = users_total(yoy_pk) if yoy_pk else None
    per_user = amt / users_now if users_now else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(kpi("Registered users", num(users_now),
                    delta_html(users_now, u_prev, "QoQ") + delta_html(users_now, u_yoy, "YoY"), "👥", "sky"),
                unsafe_allow_html=True)
    c2.markdown(kpi("Top state", top_us["state"], num(top_us["registered_user_counts"]) + " users", "🏙️", "lav"),
                unsafe_allow_html=True)
    c3.markdown(kpi("Top district", top_ud["district"], top_ud["state"], "📌", "mint"),
                unsafe_allow_html=True)
    c4.markdown(kpi("Value per user", f"₹{per_user:,.0f}", "payment value ÷ registered users", "💎", "peach"),
                unsafe_allow_html=True)

    st.write("")
    left, right = st.columns([1.35, 1])
    with left:
        show(india_map(us, "registered_user_counts", "Registered users", num,
                       f"Registered users by state · {period_label(pkey)}"))
    with right:
        show(top_bar(us, "state", "registered_user_counts", num, "Top 10 states", h=290))
        show(top_bar(ud, "name", "registered_user_counts", num, "Top 10 districts", h=290))

    section("Phone brands")
    ub_periods = sorted(agg_user["pkey"].unique().tolist())
    ub_pk = max([k for k in ub_periods if k <= pkey], default=ub_periods[0])
    if ub_pk != pkey:
        st.caption(f"ℹ️ Device-brand data is available only up to {period_label(ub_periods[-1])}; "
                   f"showing {period_label(ub_pk)} instead.")
    brands = (agg_user[agg_user["pkey"] == ub_pk].groupby("brand")["user_counts"].sum().reset_index())
    brands["share"] = brands["user_counts"] / brands["user_counts"].sum() * 100
    a, b = st.columns(2)
    with a:
        bb = brands.sort_values("user_counts", ascending=False).head(10).sort_values("user_counts")
        fig = px.bar(bb, x="user_counts", y="brand", orientation="h", text=bb["share"].map("{:.1f}%".format),
                     color="user_counts", color_continuous_scale=SCALE[1:])
        fig.update_traces(textposition="outside", cliponaxis=False, marker_line_width=0)
        fig.update_layout(coloraxis_showscale=False, bargap=0.35)
        fig.update_xaxes(visible=False)
        show(style(fig, f"Top brands · {period_label(ub_pk)}", 400))
    with b:
        top_brands = brands.sort_values("user_counts", ascending=False).head(6)["brand"].tolist()
        bt = agg_user.groupby(["pkey", "brand"])["user_counts"].sum().reset_index()
        bt["share"] = bt["user_counts"] / bt.groupby("pkey")["user_counts"].transform("sum") * 100
        bt = bt[bt["brand"].isin(top_brands)].sort_values("pkey")
        bt["period"] = bt["pkey"].map(period_label)
        fig = px.line(bt, x="period", y="share", color="brand", markers=True, color_discrete_sequence=COLORWAY)
        fig.update_xaxes(type="category", categoryorder="array",
                         categoryarray=[period_label(k) for k in ub_periods])
        fig.update_yaxes(ticksuffix="%")
        show(style(fig, "Brand share over time", 400, legend=True))

    section("User growth")
    show(trend_fig(map_user, "registered_user_counts", num, "Registered users · national trend", pkey, kind="bar"))

# ============================================================================
# TAB 3 - STATE EXPLORER
# ============================================================================
with tab_state:
    default_i = all_states.index("Maharashtra") if "Maharashtra" in all_states else 0
    state = st.selectbox("Choose a state / UT", all_states, index=default_i)

    s_tx = agg_tx[(agg_tx["state"] == state) & (agg_tx["pkey"] == pkey)]
    s_cnt, s_amt = s_tx["trans_counts"].sum(), s_tx["amount"].sum()
    s_users = map_user.loc[(map_user["state"] == state) & (map_user["pkey"] == pkey),
                           "registered_user_counts"].sum()
    s_prev = agg_tx[(agg_tx["state"] == state) & (agg_tx["pkey"] == prev_pk)]["amount"].sum() if prev_pk else None
    s_yoy = agg_tx[(agg_tx["state"] == state) & (agg_tx["pkey"] == yoy_pk)]["amount"].sum() if yoy_pk else None
    rank = int(agg_tx[agg_tx["pkey"] == pkey].groupby("state")["amount"].sum()
               .rank(ascending=False)[state])

    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(kpi("Payment value", inr(s_amt),
                    delta_html(s_amt, s_prev, "QoQ") + delta_html(s_amt, s_yoy, "YoY"), "💰", "mint"),
                unsafe_allow_html=True)
    c2.markdown(kpi("Transactions", num(s_cnt), f"avg ₹{(s_amt / s_cnt if s_cnt else 0):,.0f} per txn", "🔁", "lav"),
                unsafe_allow_html=True)
    c3.markdown(kpi("Registered users", num(s_users), f"₹{(s_amt / s_users if s_users else 0):,.0f} per user", "👥", "sky"),
                unsafe_allow_html=True)
    c4.markdown(kpi("National rank", f"#{rank}", f"{s_amt / amt * 100:.1f}% of India's value", "🏅", "rose"),
                unsafe_allow_html=True)

    st.write("")
    dt = (map_tx[(map_tx["state"] == state) & (map_tx["pkey"] == pkey)]
          .groupby("district")[["trans_counts", "amount"]].sum().reset_index())
    du = (map_user[(map_user["state"] == state) & (map_user["pkey"] == pkey)]
          .groupby("district")["registered_user_counts"].sum().reset_index())

    a, b = st.columns(2)
    with a:
        if not dt.empty:
            show(top_bar(dt, "district", "amount", inr, f"Top districts · payment value", h=420))
    with b:
        if not du.empty:
            show(top_bar(du, "district", "registered_user_counts", num, "Top districts · registered users", h=420))

    a, b = st.columns([1.4, 1])
    with a:
        show(trend_fig(agg_tx[agg_tx["state"] == state], "amount", inr,
                       f"{state} · payment value over time", pkey))
    with b:
        sc = agg_tx[(agg_tx["state"] == state) & (agg_tx["pkey"] == pkey)]
        donut = px.pie(sc, names="trans_type", values="amount", hole=0.62, color_discrete_sequence=COLORWAY)
        donut.update_traces(textinfo="percent", marker=dict(line=dict(color="white", width=3)),
                            hovertemplate="%{label}<br>%{percent}<extra></extra>")
        show(style(donut, "Payment categories", 380, legend=True))

    section("All districts")
    dm = dt.merge(du, on="district", how="outer").sort_values("amount", ascending=False)
    dm["Value per user (₹)"] = (dm["amount"] / dm["registered_user_counts"]).round(0)
    out = pd.DataFrame({
        "District": dm["district"],
        "Transactions": dm["trans_counts"].round(0).astype("Int64"),
        "Payment value": dm["amount"].map(lambda v: inr(v) if pd.notna(v) else "–"),
        "Registered users": dm["registered_user_counts"].astype("Int64"),
        "Value per user (₹)": dm["Value per user (₹)"].astype("Int64"),
    })
    table(out)
    st.download_button("⬇️ Download this table (CSV)", out.to_csv(index=False).encode("utf-8"),
                       file_name=f"{state.lower().replace(' ', '_')}_{pkey}.csv", mime="text/csv")

# ============================================================================
# TAB 4 - COMPARE
# ============================================================================
with tab_cmp:
    cmp_metric = st.radio("Metric", ["Payment value", "Transactions", "Registered users"],
                          horizontal=True, key="cmp_metric")
    if cmp_metric == "Payment value":
        ser = agg_tx.groupby(["state", "pkey"])["amount"].sum().reset_index(name="value")
        cf = inr
    elif cmp_metric == "Transactions":
        ser = agg_tx.groupby(["state", "pkey"])["trans_counts"].sum().reset_index(name="value")
        cf = num
    else:
        ser = map_user.groupby(["state", "pkey"])["registered_user_counts"].sum().reset_index(name="value")
        cf = num
    ser["period"] = ser["pkey"].map(period_label)

    now_df = ser[ser["pkey"] == pkey]
    default_sel = now_df.sort_values("value", ascending=False).head(3)["state"].tolist()
    chosen = st.multiselect("Pick states to compare (up to 8)", all_states, default=default_sel,
                            max_selections=8)
    if not chosen:
        st.info("Choose at least one state to see the comparison.")
    else:
        sub = ser[ser["state"].isin(chosen)].sort_values("pkey")
        fig = px.line(sub, x="period", y="value", color="state", markers=True,
                      color_discrete_sequence=COLORWAY)
        fig.update_traces(line=dict(width=3), marker=dict(size=7),
                          hovertemplate="%{x}<br>%{y:,.0f}<extra>%{fullData.name}</extra>")
        fig.update_xaxes(type="category", categoryorder="array", categoryarray=period_labels)
        show(style(fig, f"{cmp_metric} over time", 430, legend=True))

        rows = []
        for s in chosen:
            cur = ser[(ser["state"] == s) & (ser["pkey"] == pkey)]["value"].sum()
            pv = ser[(ser["state"] == s) & (ser["pkey"] == prev_pk)]["value"].sum() if prev_pk else None
            yv = ser[(ser["state"] == s) & (ser["pkey"] == yoy_pk)]["value"].sum() if yoy_pk else None
            qoq, yoy = pct_change(cur, pv), pct_change(cur, yv)
            rows.append({"State": s, period_label(pkey): cf(cur),
                         "QoQ %": f"{qoq:+.1f}%" if qoq is not None else "–",
                         "YoY %": f"{yoy:+.1f}%" if yoy is not None else "–"})
        section(f"Snapshot · {period_label(pkey)}")
        table(pd.DataFrame(rows))

    section("Who earns the most per user?")
    pu = (agg_tx[agg_tx["pkey"] == pkey].groupby("state")["amount"].sum().reset_index()
          .merge(us, on="state"))
    pu["per_user"] = pu["amount"] / pu["registered_user_counts"]
    show(top_bar(pu, "state", "per_user", lambda v: f"₹{v:,.0f}",
                 f"Payment value per registered user · {period_label(pkey)}", n=15, h=520))

st.markdown('<div class="footer">Data: PhonePe Pulse open data, 2018 Q1 – 2022 Q4 · '
            'Device-brand data ends at 2022 Q1 · Unofficial, educational dashboard.</div>',
            unsafe_allow_html=True)
