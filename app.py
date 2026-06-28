import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

st.set_page_config(
    page_title="BookSense Analytics",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="collapsed"
)

from analysis.cleaner import load_and_clean
from analysis.insights import (
    get_basic_stats,
    get_hidden_gems,
    get_price_to_value_score,
    get_genre_trend,
    get_top_authors,
    get_yearly_avg_rating,
)

# ── Custom CSS ────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background: #080810; }

/* ── TOP NAV ── */
.topnav {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 8px;
    margin-bottom: 32px;
    border-bottom: 1px solid #1e1e2e;
    background: #0c0c18;
    border-radius: 0 0 16px 16px;
}
.topnav-logo {
    font-family: 'Playfair Display', serif;
    font-size: 22px;
    font-weight: 900;
    color: #f0f0ff;
    padding: 16px 0;
    letter-spacing: -0.5px;
}
.topnav-logo span { color: #7b9cff; }
.topnav-links { display: flex; gap: 4px; }
.nav-btn {
    padding: 8px 20px;
    border-radius: 8px;
    font-size: 13px;
    font-weight: 500;
    color: #8888aa;
    cursor: pointer;
    transition: all 0.2s;
    border: none;
    background: transparent;
    text-decoration: none;
}
.nav-btn:hover { color: #f0f0ff; background: #1e1e2e; }
.nav-btn.active {
    color: #7b9cff;
    background: rgba(123,156,255,0.12);
    border: 1px solid rgba(123,156,255,0.2);
}

/* ── HERO ── */
.hero {
    background: linear-gradient(135deg, #0d0d1f 0%, #111128 40%, #0a1628 100%);
    border: 1px solid #1e1e3a;
    border-radius: 20px;
    padding: 72px 56px;
    margin-bottom: 48px;
    position: relative;
    overflow: hidden;
    text-align: center;
}
.hero::before {
    content: '';
    position: absolute;
    top: -80px; left: 50%;
    transform: translateX(-50%);
    width: 500px; height: 500px;
    background: radial-gradient(circle, rgba(123,156,255,0.08) 0%, transparent 70%);
    pointer-events: none;
}
.hero-badge {
    display: inline-block;
    background: rgba(123,156,255,0.1);
    border: 1px solid rgba(123,156,255,0.25);
    color: #7b9cff;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    padding: 5px 16px;
    border-radius: 20px;
    margin-bottom: 20px;
}
.hero-title {
    font-family: 'Playfair Display', serif;
    font-size: 64px;
    font-weight: 900;
    color: #f0f0ff;
    line-height: 1.05;
    margin: 0 0 16px;
}
.hero-title span { color: #7b9cff; }
.hero-sub {
    color: #6666aa;
    font-size: 18px;
    font-weight: 300;
    max-width: 560px;
    margin: 0 auto 36px;
    line-height: 1.6;
}
.hero-stats {
    display: flex;
    justify-content: center;
    gap: 48px;
    margin-top: 40px;
    padding-top: 40px;
    border-top: 1px solid #1e1e3a;
}
.hero-stat-val {
    font-family: 'Playfair Display', serif;
    font-size: 32px;
    font-weight: 700;
    color: #f0f0ff;
}
.hero-stat-label {
    font-size: 12px;
    color: #555577;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-top: 4px;
}

/* ── FEATURE CARDS (home page) ── */
.feature-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
    margin: 32px 0;
}
.feature-card {
    background: #0e0e1c;
    border: 1px solid #1e1e2e;
    border-radius: 16px;
    padding: 28px 24px;
    transition: border-color 0.2s, transform 0.2s;
    cursor: pointer;
}
.feature-card:hover {
    border-color: #3a3a6a;
    transform: translateY(-2px);
}
.feature-icon {
    width: 48px; height: 48px;
    border-radius: 12px;
    display: flex; align-items: center; justify-content: center;
    font-size: 22px;
    margin-bottom: 16px;
}
.fi-blue   { background: linear-gradient(135deg, #1a2a5a, #2a3a8a); border: 1px solid #2a3a7a; }
.fi-green  { background: linear-gradient(135deg, #0a2a1a, #1a4a2a); border: 1px solid #1a3a2a; }
.fi-amber  { background: linear-gradient(135deg, #2a1a00, #4a3000); border: 1px solid #3a2a00; }
.fi-purple { background: linear-gradient(135deg, #1a0a3a, #2a1a5a); border: 1px solid #2a1a4a; }
.feature-title {
    font-size: 15px; font-weight: 600;
    color: #d0d0f0; margin-bottom: 6px;
}
.feature-desc { font-size: 12px; color: #555577; line-height: 1.5; }

/* ── KPI CARDS ── */
.kpi-row {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 14px;
    margin-bottom: 36px;
}
.kpi-card {
    background: #0e0e1c;
    border: 1px solid #1e1e2e;
    border-radius: 14px;
    padding: 22px 24px;
    position: relative;
    overflow: hidden;
}
.kpi-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
}
.kpi-card.c1::before { background: linear-gradient(90deg, #7b9cff, #4a6fd4); }
.kpi-card.c2::before { background: linear-gradient(90deg, #4ade80, #22c55e); }
.kpi-card.c3::before { background: linear-gradient(90deg, #fbbf24, #f59e0b); }
.kpi-card.c4::before { background: linear-gradient(90deg, #a78bfa, #7c3aed); }
.kpi-icon {
    font-size: 28px;
    margin-bottom: 10px;
    display: block;
}
.kpi-val {
    font-family: 'Playfair Display', serif;
    font-size: 32px; font-weight: 700;
    color: #f0f0ff; line-height: 1;
}
.kpi-lbl {
    font-size: 11px; font-weight: 600;
    letter-spacing: 0.1em; text-transform: uppercase;
    color: #444466; margin-top: 6px;
}

/* ── SECTION HEADERS ── */
.sec-head {
    display: flex; align-items: center; gap: 14px;
    margin: 44px 0 22px;
}
.sec-icon {
    width: 42px; height: 42px;
    border-radius: 10px;
    display: flex; align-items: center; justify-content: center;
    font-size: 20px; flex-shrink: 0;
}
.si-blue   { background: linear-gradient(135deg,#1a2a5a,#2a3a8a); border:1px solid #2a3a7a; }
.si-green  { background: linear-gradient(135deg,#0a2a1a,#1a4a2a); border:1px solid #1a3a2a; }
.si-amber  { background: linear-gradient(135deg,#2a1a00,#4a3000); border:1px solid #3a2a00; }
.si-purple { background: linear-gradient(135deg,#1a0a3a,#2a1a5a); border:1px solid #2a1a4a; }
.si-pink   { background: linear-gradient(135deg,#2a0a1a,#4a1a2a); border:1px solid #3a1a2a; }
.si-teal   { background: linear-gradient(135deg,#0a1a2a,#0a2a3a); border:1px solid #0a2a3a; }
.sec-title {
    font-family: 'Playfair Display', serif;
    font-size: 24px; font-weight: 700; color: #f0f0ff; margin: 0;
}
.sec-desc { font-size: 13px; color: #555577; margin: 3px 0 0; }

/* ── DIVIDER ── */
.fdiv {
    height: 1px;
    background: linear-gradient(90deg, transparent, #1e1e3a, transparent);
    margin: 44px 0;
}

/* ── FOOTER ── */
.footer {
    text-align: center; color: #333355; font-size: 12px;
    padding: 28px 0 12px;
    border-top: 1px solid #111122;
    margin-top: 56px;
}

#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 0 !important; max-width: 1280px; }
[data-testid="stSidebar"] { display: none; }
</style>
""", unsafe_allow_html=True)


# ── Sub-genre classifier ──────────────────────────────────────
SUBGENRE_MAP = {
    "harry potter": "Fantasy", "twilight": "Fantasy", "hunger games": "Sci-Fi",
    "divergent": "Sci-Fi", "maze runner": "Sci-Fi", "ender": "Sci-Fi",
    "diary of a wimpy kid": "Children's", "dog man": "Children's", "big nate": "Children's",
    "wimpy kid": "Children's", "captain underpants": "Children's",
    "little blue truck": "Children's", "frozen": "Children's", "dr. seuss": "Children's",
    "gone girl": "Thriller", "girl on the train": "Thriller",
    "da vinci": "Thriller", "inferno": "Thriller", "angels": "Thriller",
    "1984": "Classic", "to kill a mockingbird": "Classic", "animal farm": "Classic",
    "great gatsby": "Classic", "catcher": "Classic",
    "fault in our stars": "Romance", "nicholas sparks": "Romance", "notebook": "Romance",
}
NONFICTION_MAP = {
    "diet": "Health", "smoothie": "Health", "keto": "Health", "whole30": "Health",
    "body": "Health", "eat": "Health", "food": "Health", "grain": "Health",
    "money": "Finance", "rich": "Finance", "invest": "Finance", "financial": "Finance",
    "millionaire": "Finance", "budget": "Finance", "wealth": "Finance",
    "habit": "Self-Help", "power": "Self-Help", "mindset": "Self-Help",
    "atomic": "Self-Help", "subtle art": "Self-Help", "dare": "Self-Help",
    "grit": "Self-Help", "ikigai": "Self-Help", "think": "Self-Help",
    "obama": "Biography", "trump": "Biography", "clinton": "Biography",
    "michelle": "Biography", "becoming": "Biography", "portrait": "Biography",
    "history": "History", "war": "History", "american sniper": "History",
    "bible": "Spirituality", "prayer": "Spirituality", "jesus": "Spirituality", "faith": "Spirituality",
    "yoga": "Mindfulness", "mindful": "Mindfulness", "meditat": "Mindfulness", "gratitude": "Mindfulness",
    "parenting": "Parenting", "baby": "Parenting", "toddler": "Parenting",
}

def classify_subgenre(row):
    n = row["name"].lower()
    if row["genre"] == "Fiction":
        for k, v in SUBGENRE_MAP.items():
            if k in n: return v
        return "General Fiction"
    else:
        for k, v in NONFICTION_MAP.items():
            if k in n: return v
        return "General Non-Fiction"

@st.cache_data
def load_data():
    df = load_and_clean()
    df["subgenre"] = df.apply(classify_subgenre, axis=1)
    return df

df = load_data()

# ── Chart theme ───────────────────────────────────────────────
CT = {
    "paper_bgcolor": "#0e0e1c", "plot_bgcolor": "#0e0e1c",
    "font": {"color": "#8888aa", "family": "Inter"},
}
COLORS = ["#7b9cff","#4ade80","#fbbf24","#f472b6","#a78bfa","#38bdf8","#fb923c","#34d399","#e879f9","#facc15"]

def theme(fig, h=380):
    fig.update_layout(**CT, height=h, margin=dict(l=10,r=10,t=20,b=10),
                      legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=11)))
    fig.update_xaxes(gridcolor="#161626", linecolor="#1e1e2e")
    fig.update_yaxes(gridcolor="#161626", linecolor="#1e1e2e")
    return fig

# ── Session state for page ────────────────────────────────────
if "page" not in st.session_state:
    st.session_state.page = "Home"

# ── TOP NAV ───────────────────────────────────────────────────
pages = ["Home", "Overview", "Trends", "Hidden Gems", "Price Analysis", "AI Insights"]
page_icons = {"Home":"🏠","Overview":"📊","Trends":"📈","Hidden Gems":"💎","Price Analysis":"💰","AI Insights":"🤖"}

cols = st.columns([2, 5, 1])
with cols[0]:
    st.markdown('<div class="topnav-logo">Book<span>Sense</span></div>', unsafe_allow_html=True)
with cols[1]:
    nav_cols = st.columns(len(pages))
    for i, p in enumerate(pages):
        with nav_cols[i]:
            is_active = st.session_state.page == p
            style = "color:#7b9cff;background:rgba(123,156,255,0.12);border:1px solid rgba(123,156,255,0.2);border-radius:8px;padding:7px 16px;font-size:13px;font-weight:600;" if is_active else "color:#666688;background:transparent;border:1px solid transparent;border-radius:8px;padding:7px 16px;font-size:13px;"
            if st.button(f"{page_icons[p]} {p}", key=f"nav_{p}", use_container_width=True):
                st.session_state.page = p
                st.rerun()

st.markdown('<div class="fdiv"></div>', unsafe_allow_html=True)

page = st.session_state.page

# ══════════════════════════════════════════════════════════════
# PAGE: HOME
# ══════════════════════════════════════════════════════════════
if page == "Home":
    stats = get_basic_stats(df)
    st.markdown(f"""
    <div class="hero">
        <div class="hero-badge">✦ Amazon Bestsellers 2009 – 2019</div>
        <div class="hero-title">Decode What<br>Makes a Book<span> Sell</span></div>
        <div class="hero-sub">10 years of bestseller data, decoded. Discover hidden gems, value picks, genre trends, and the authors who dominated the charts.</div>
        <div class="hero-stats">
            <div>
                <div class="hero-stat-val">{stats['total_books']}</div>
                <div class="hero-stat-label">Unique Books</div>
            </div>
            <div>
                <div class="hero-stat-val">{stats['avg_rating']}</div>
                <div class="hero-stat-label">Avg Rating</div>
            </div>
            <div>
                <div class="hero-stat-val">${stats['avg_price']}</div>
                <div class="hero-stat-label">Avg Price</div>
            </div>
            <div>
                <div class="hero-stat-val">{df['subgenre'].nunique()}</div>
                <div class="hero-stat-label">Sub-Genres</div>
            </div>
            <div>
                <div class="hero-stat-val">10</div>
                <div class="hero-stat-label">Years of Data</div>
            </div>
        </div>
    </div>

    <div class="feature-grid">
        <div class="feature-card">
            <div class="feature-icon fi-blue">📊</div>
            <div class="feature-title">Overview</div>
            <div class="feature-desc">KPIs, sub-genre breakdown, and top authors at a glance.</div>
        </div>
        <div class="feature-card">
            <div class="feature-icon fi-green">📈</div>
            <div class="feature-title">Trends</div>
            <div class="feature-desc">See how genres rose and fell across a decade of bestsellers.</div>
        </div>
        <div class="feature-card">
            <div class="feature-icon fi-purple">💎</div>
            <div class="feature-title">Hidden Gems</div>
            <div class="feature-desc">High-rated books with low reviews — the underrated picks.</div>
        </div>
        <div class="feature-card">
            <div class="feature-icon fi-amber">💰</div>
            <div class="feature-title">Price Analysis</div>
            <div class="feature-desc">Best value books ranked by our custom Price-to-Value score.</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Quick genre split chart on home
    st.markdown("""
    <div class="sec-head">
        <div class="sec-icon si-blue">🎭</div>
        <div>
            <div class="sec-title">Sub-Genre Landscape</div>
            <div class="sec-desc">All 550 entries classified into meaningful sub-categories</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    sg = df.groupby("subgenre").size().reset_index(name="count").sort_values("count", ascending=False)
    fig_home = px.bar(sg, x="subgenre", y="count", color="subgenre",
                      color_discrete_sequence=COLORS)
    fig_home.update_traces(marker_line_width=0)
    fig_home.update_layout(showlegend=False)
    theme(fig_home, 340)
    fig_home.update_xaxes(tickangle=-30)
    st.plotly_chart(fig_home, use_container_width=True)

# ══════════════════════════════════════════════════════════════
# PAGE: OVERVIEW
# ══════════════════════════════════════════════════════════════
elif page == "Overview":
    # Filters
    with st.expander("⚙️ Filters", expanded=False):
        fc1, fc2, fc3 = st.columns(3)
        all_sg = sorted(df["subgenre"].unique())
        sel_sg = fc1.multiselect("Sub-Genre", all_sg, default=all_sg)
        yr = fc2.slider("Year Range", int(df["year"].min()), int(df["year"].max()),
                        (int(df["year"].min()), int(df["year"].max())))
        pr = fc3.slider("Max Price ($)", 0, int(df["price"].max()), int(df["price"].max()))

    fdf = df[df["subgenre"].isin(sel_sg) & df["year"].between(yr[0],yr[1]) & (df["price"]<=pr)]
    stats = get_basic_stats(fdf)

    st.markdown(f"""
    <div class="kpi-row">
        <div class="kpi-card c1">
            <span class="kpi-icon">📖</span>
            <div class="kpi-val">{stats['total_books']}</div>
            <div class="kpi-lbl">Unique Books</div>
        </div>
        <div class="kpi-card c2">
            <span class="kpi-icon">⭐</span>
            <div class="kpi-val">{stats['avg_rating']}</div>
            <div class="kpi-lbl">Avg Rating</div>
        </div>
        <div class="kpi-card c3">
            <span class="kpi-icon">💵</span>
            <div class="kpi-val">${stats['avg_price']}</div>
            <div class="kpi-lbl">Avg Price</div>
        </div>
        <div class="kpi-card c4">
            <span class="kpi-icon">🏷️</span>
            <div class="kpi-val">{fdf['subgenre'].nunique()}</div>
            <div class="kpi-lbl">Sub-Genres</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Sub-genre donut + bar
    st.markdown("""
    <div class="sec-head">
        <div class="sec-icon si-blue">🎭</div>
        <div><div class="sec-title">Sub-Genre Breakdown</div>
        <div class="sec-desc">Auto-classified from book titles</div></div>
    </div>""", unsafe_allow_html=True)

    c1, c2 = st.columns([1.3, 1])
    sg = fdf.groupby("subgenre").size().reset_index(name="count").sort_values("count", ascending=True)
    with c1:
        fig = px.bar(sg, x="count", y="subgenre", orientation="h", color="count",
                     color_continuous_scale=[[0,"#0d1a3a"],[1,"#7b9cff"]])
        fig.update_traces(marker_line_width=0)
        fig.update_layout(coloraxis_showscale=False)
        theme(fig)
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig2 = px.pie(sg, values="count", names="subgenre",
                      color_discrete_sequence=COLORS, hole=0.6)
        fig2.update_traces(textinfo="percent", textfont_size=10,
                           marker=dict(line=dict(color="#080810", width=2)))
        fig2.update_layout(showlegend=True, legend=dict(font=dict(size=10), bgcolor="rgba(0,0,0,0)"))
        theme(fig2)
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown('<div class="fdiv"></div>', unsafe_allow_html=True)

    # Top authors + rating by year
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("""<div class="sec-head" style="margin-top:0">
            <div class="sec-icon si-amber">🏆</div>
            <div><div class="sec-title">Top Authors</div>
            <div class="sec-desc">Most bestseller appearances</div></div>
        </div>""", unsafe_allow_html=True)
        auth = get_top_authors(fdf)
        fig = px.bar(auth, x="appearances", y="author", orientation="h",
                     color="appearances", color_continuous_scale=[[0,"#1a1000"],[1,"#fbbf24"]])
        fig.update_traces(marker_line_width=0)
        fig.update_layout(coloraxis_showscale=False)
        fig.update_yaxes(autorange="reversed")
        theme(fig, 360)
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.markdown("""<div class="sec-head" style="margin-top:0">
            <div class="sec-icon si-green">⭐</div>
            <div><div class="sec-title">Rating by Year</div>
            <div class="sec-desc">Average reader score per year</div></div>
        </div>""", unsafe_allow_html=True)
        yr_df = get_yearly_avg_rating(fdf)
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=yr_df["year"], y=yr_df["user_rating"],
            mode="lines+markers",
            line=dict(color="#4ade80", width=2.5, shape="spline"),
            marker=dict(size=8, color="#4ade80", line=dict(color="#080810", width=2)),
            fill="tozeroy", fillcolor="rgba(74,222,128,0.06)"
        ))
        theme(fig, 360)
        fig.update_yaxes(range=[4.4, 4.9])
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("""
    <div class="footer">
        BookSense · Built with Python, Pandas & Streamlit · Amazon Bestsellers 2009–2019
    </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
# PAGE: TRENDS
# ══════════════════════════════════════════════════════════════
elif page == "Trends":
    with st.expander("⚙️ Filters", expanded=False):
        tc1, tc2 = st.columns(2)
        all_sg = sorted(df["subgenre"].unique())
        sel_sg = tc1.multiselect("Sub-Genre", all_sg, default=all_sg)
        yr = tc2.slider("Year Range", int(df["year"].min()), int(df["year"].max()),
                        (int(df["year"].min()), int(df["year"].max())))

    fdf = df[df["subgenre"].isin(sel_sg) & df["year"].between(yr[0], yr[1])]

    st.markdown("""<div class="sec-head">
        <div class="sec-icon si-green">📈</div>
        <div><div class="sec-title">Bestseller Trends Over Time</div>
        <div class="sec-desc">How sub-genres dominated the charts year by year</div></div>
    </div>""", unsafe_allow_html=True)

    trend = fdf.groupby(["year","subgenre"]).size().reset_index(name="count")
    fig = px.line(trend, x="year", y="count", color="subgenre",
                  markers=True, color_discrete_sequence=COLORS, line_shape="spline")
    fig.update_traces(line_width=2.5, marker_size=7)
    theme(fig, 420)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="fdiv"></div>', unsafe_allow_html=True)

    # Heatmap
    st.markdown("""<div class="sec-head">
        <div class="sec-icon si-purple">🗺️</div>
        <div><div class="sec-title">Sub-Genre Heatmap</div>
        <div class="sec-desc">Intensity of each sub-genre across years</div></div>
    </div>""", unsafe_allow_html=True)

    pivot = trend.pivot(index="subgenre", columns="year", values="count").fillna(0)
    fig2 = px.imshow(pivot, color_continuous_scale=[[0,"#0a0a18"],[0.5,"#2a2a6a"],[1,"#7b9cff"]],
                     aspect="auto")
    fig2.update_layout(coloraxis_showscale=True)
    theme(fig2, 380)
    st.plotly_chart(fig2, use_container_width=True)

    st.markdown('<div class="fdiv"></div>', unsafe_allow_html=True)

    # Fiction vs Non-Fiction over years
    st.markdown("""<div class="sec-head">
        <div class="sec-icon si-teal">⚖️</div>
        <div><div class="sec-title">Fiction vs Non-Fiction</div>
        <div class="sec-desc">Battle for the bestseller list</div></div>
    </div>""", unsafe_allow_html=True)

    gv = fdf.groupby(["year","genre"]).size().reset_index(name="count")
    fig3 = px.area(gv, x="year", y="count", color="genre",
                   color_discrete_map={"Fiction":"#7b9cff","Non Fiction":"#f472b6"},
                   line_shape="spline")
    fig3.update_traces(line_width=2)
    theme(fig3, 340)
    st.plotly_chart(fig3, use_container_width=True)

    st.markdown("""<div class="footer">BookSense · Built with Python, Pandas & Streamlit</div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
# PAGE: HIDDEN GEMS
# ══════════════════════════════════════════════════════════════
elif page == "Hidden Gems":
    st.markdown("""<div class="sec-head">
        <div class="sec-icon si-purple">💎</div>
        <div><div class="sec-title">Hidden Gems</div>
        <div class="sec-desc">High-rated books that haven't gone viral yet — underrated picks worth your time</div></div>
    </div>""", unsafe_allow_html=True)

    gc1, gc2, gc3 = st.columns(3)
    max_rev = gc1.slider("Max Reviews", 500, 15000, 5000, step=250)
    min_rat = gc2.slider("Min Rating", 4.0, 5.0, 4.5, step=0.1)
    genre_f = gc3.selectbox("Genre", ["All", "Fiction", "Non Fiction"])

    fdf = df.copy()
    if genre_f != "All":
        fdf = fdf[fdf["genre"] == genre_f]

    gems = get_hidden_gems(fdf, max_reviews=max_rev, min_rating=min_rat)

    if not gems.empty:
        m1, m2, m3 = st.columns(3)
        m1.metric("💎 Gems Found", len(gems))
        m2.metric("⭐ Avg Rating", round(gems["user_rating"].mean(), 2))
        m3.metric("💰 Avg Price", f"${round(gems['price'].mean(), 2)}")

        st.markdown('<div class="fdiv"></div>', unsafe_allow_html=True)

        # Bubble chart
        st.markdown("""<div class="sec-head">
            <div class="sec-icon si-blue">🫧</div>
            <div><div class="sec-title">Gem Bubble Map</div>
            <div class="sec-desc">X = reviews · Y = rating · Size = price</div></div>
        </div>""", unsafe_allow_html=True)

        fig = px.scatter(gems.head(40), x="reviews", y="user_rating",
                         size=gems.head(40)["price"].clip(lower=1),
                         color="genre", hover_name="name",
                         hover_data=["author","price"],
                         color_discrete_map={"Fiction":"#7b9cff","Non Fiction":"#f472b6"},
                         size_max=28)
        fig.update_traces(marker=dict(line=dict(color="#080810", width=1.5), opacity=0.85))
        theme(fig, 400)
        st.plotly_chart(fig, use_container_width=True)

        st.markdown('<div class="fdiv"></div>', unsafe_allow_html=True)

        st.markdown("""<div class="sec-head">
            <div class="sec-icon si-green">📋</div>
            <div><div class="sec-title">Full Gems List</div>
            <div class="sec-desc">Sorted by rating, then fewest reviews</div></div>
        </div>""", unsafe_allow_html=True)

        st.dataframe(gems[["name","author","user_rating","reviews","price","genre"]],
                     use_container_width=True, hide_index=True)
    else:
        st.info("No hidden gems found with these filters. Try relaxing the sliders.")

    st.markdown("""<div class="footer">BookSense · Built with Python, Pandas & Streamlit</div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
# PAGE: PRICE ANALYSIS
# ══════════════════════════════════════════════════════════════
elif page == "Price Analysis":
    with st.expander("⚙️ Filters", expanded=False):
        pc1, pc2 = st.columns(2)
        all_sg = sorted(df["subgenre"].unique())
        sel_sg = pc1.multiselect("Sub-Genre", all_sg, default=all_sg)
        yr = pc2.slider("Year Range", int(df["year"].min()), int(df["year"].max()),
                        (int(df["year"].min()), int(df["year"].max())))

    fdf = df[df["subgenre"].isin(sel_sg) & df["year"].between(yr[0], yr[1])]

    # Price-to-Value
    st.markdown("""<div class="sec-head">
        <div class="sec-icon si-amber">🏅</div>
        <div><div class="sec-title">Price-to-Value Score</div>
        <div class="sec-desc">Formula: (rating × log(reviews+1)) / (price+1) — higher = better deal</div></div>
    </div>""", unsafe_allow_html=True)

    pvt = get_price_to_value_score(fdf).head(15)
    fig = px.bar(pvt, x="pvt_score", y="name", orientation="h",
                 color="pvt_score",
                 color_continuous_scale=[[0,"#1a0a00"],[0.5,"#f59e0b"],[1,"#fbbf24"]],
                 hover_data=["author","user_rating","reviews","price"])
    fig.update_traces(marker_line_width=0)
    fig.update_layout(coloraxis_showscale=False)
    fig.update_yaxes(autorange="reversed")
    theme(fig, 460)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="fdiv"></div>', unsafe_allow_html=True)

    # Price distribution
    st.markdown("""<div class="sec-head">
        <div class="sec-icon si-pink">📦</div>
        <div><div class="sec-title">Price Distribution by Sub-Genre</div>
        <div class="sec-desc">Which categories cost more — and which are budget-friendly</div></div>
    </div>""", unsafe_allow_html=True)

    fig2 = px.box(fdf[fdf["price"] > 0], x="subgenre", y="price",
                  color="subgenre", color_discrete_sequence=COLORS, points="outliers")
    fig2.update_traces(marker_size=4)
    fig2.update_layout(showlegend=False)
    fig2.update_xaxes(tickangle=-30)
    theme(fig2, 400)
    st.plotly_chart(fig2, use_container_width=True)

    st.markdown('<div class="fdiv"></div>', unsafe_allow_html=True)

    # Avg price by year
    st.markdown("""<div class="sec-head">
        <div class="sec-icon si-teal">📉</div>
        <div><div class="sec-title">Average Price Over Time</div>
        <div class="sec-desc">Did bestsellers get cheaper or pricier across the decade?</div></div>
    </div>""", unsafe_allow_html=True)

    py = fdf[fdf["price"] > 0].groupby("year")["price"].mean().round(2).reset_index()
    fig3 = go.Figure()
    fig3.add_trace(go.Scatter(
        x=py["year"], y=py["price"],
        mode="lines+markers",
        line=dict(color="#38bdf8", width=2.5, shape="spline"),
        marker=dict(size=8, color="#38bdf8", line=dict(color="#080810", width=2)),
        fill="tozeroy", fillcolor="rgba(56,189,248,0.06)"
    ))
    theme(fig3, 320)
    st.plotly_chart(fig3, use_container_width=True)

    st.markdown("""<div class="footer">BookSense · Built with Python, Pandas & Streamlit</div>""", unsafe_allow_html=True)
    # ══════════════════════════════════════════════════════════════
# PAGE: AI INSIGHTS
# ══════════════════════════════════════════════════════════════
elif page == "AI Insights":
    from analysis.ai_summary import generate_ai_summary, generate_book_recommendation
    from analysis.insights import get_price_to_value_score, get_top_authors, get_hidden_gems

    st.markdown("""<div class="sec-head">
        <div class="sec-icon si-purple">🤖</div>
        <div><div class="sec-title">AI Insights</div>
        <div class="sec-desc">Powered by Groq · LLaMA 3 · Instant analysis of 10 years of data</div></div>
    </div>""", unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["📊 Data Summary", "📖 Book Recommender"])

    with tab1:
        st.markdown("Click the button to generate a fresh AI analysis of the entire dataset.")

        if st.button("✨ Generate AI Summary", use_container_width=True):
            with st.spinner("🤖 AI is analysing 10 years of bestseller data..."):
                try:
                    sg_counts = df.groupby("subgenre").size().reset_index(name="count").sort_values("count", ascending=False)
                    top_auth  = get_top_authors(df)
                    gems      = get_hidden_gems(df)
                    pvt       = get_price_to_value_score(df)

                    summary = generate_ai_summary(df, sg_counts, top_auth, gems, pvt)

                    st.markdown("""
                    <div style="background:#0e0e1c;border:1px solid #2a2a4a;border-radius:14px;padding:28px 32px;margin-top:16px;">
                    <div style="font-size:11px;font-weight:600;letter-spacing:0.12em;text-transform:uppercase;color:#7b9cff;margin-bottom:16px;">
                    ✦ AI Generated Analysis
                    </div>
                    """, unsafe_allow_html=True)

                    # Display each line nicely
                    for line in summary.strip().split('\n'):
                        if line.strip():
                            if line[0].isdigit():
                                parts = line.split(':', 1)
                                if len(parts) == 2:
                                    st.markdown(f"**{parts[0]}:** {parts[1]}")
                                else:
                                    st.markdown(line)
                            elif "CONCLUSION" in line.upper():
                                st.markdown("---")
                                st.markdown(f"**{line}**")
                            else:
                                st.markdown(line)

                    st.markdown("</div>", unsafe_allow_html=True)

                except Exception as e:
                    st.error(f"API error: {e}. Check your GROQ_API_KEY in .env file.")

    with tab2:
        st.markdown("Tell us your preferences and get personalised book picks.")

        rc1, rc2, rc3 = st.columns(3)
        pref_genre    = rc1.selectbox("Genre", ["Fiction", "Non Fiction"])
        pref_rating   = rc2.slider("Minimum Rating", 4.0, 5.0, 4.5, step=0.1)
        pref_price    = rc3.slider("Max Price ($)", 0, 50, 20)

        if st.button("🎯 Get AI Recommendations", use_container_width=True):
            with st.spinner("🤖 Finding your perfect books..."):
                try:
                    recs = generate_book_recommendation(pref_genre, pref_rating, pref_price, df)

                    st.markdown("""
                    <div style="background:#0e0e1c;border:1px solid #2a2a4a;border-radius:14px;padding:28px 32px;margin-top:16px;">
                    <div style="font-size:11px;font-weight:600;letter-spacing:0.12em;text-transform:uppercase;color:#4ade80;margin-bottom:16px;">
                    ✦ Your Personalised Picks
                    </div>
                    """, unsafe_allow_html=True)

                    for line in recs.strip().split('\n'):
                        if line.strip():
                            if line.startswith("📖"):
                                st.markdown(f"### {line}")
                            elif line.startswith("Why:"):
                                st.markdown(f"_{line}_")
                            else:
                                st.markdown(line)

                    st.markdown("</div>", unsafe_allow_html=True)

                except Exception as e:
                    st.error(f"API error: {e}. Check your GROQ_API_KEY in .env file.")

    st.markdown("""<div class="footer">BookSense · AI powered by Groq & LLaMA 3</div>""", unsafe_allow_html=True)