import streamlit as st
import streamlit.components.v1 as components

from globe import make_globe, make_globe_html
from data_loader import load_data

st.set_page_config(
    page_title="OrbitGuard | Orbital Intelligence",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

with open("style.css", encoding="utf-8") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


def html(s):
    # Strip leading spaces so Markdown never treats the HTML as a code block.
    st.markdown(" ".join(l.strip() for l in s.splitlines() if l.strip()), unsafe_allow_html=True)


df = load_data()
n_objects = len(df)
n_flagged = int(df["FLAGGED"].sum())
n_zones = df.loc[df["CLUSTER"] != "Noise", "CLUSTER"].nunique()

html("""
<div class="topbar">
    <div class="brand">
        <span class="brand-icon">✦</span>
        <span>ORBIT<span class="brand-highlight">GUARD</span></span>
    </div>
    <div class="live-status"><span class="status-dot"></span>CATALOG DATA</div>
</div>
""")

tab1, tab2, tab3, tab4 = st.tabs([
    "◉  Orbit Map", "⌖  Risk Checker", "✧  Ask Mission Control", "▤  Model Lab"
])

with tab1:
    left, right = st.columns([1, 1.15], gap="large")

    with left:
        html("""
        <div class="hero-copy">
            <div class="eyebrow"><span class="eyebrow-dot"></span>SPACE SITUATIONAL AWARENESS</div>
            <h1 class="hero-title">Orbit<span class="title-accent">Guard</span></h1>
            <div class="hero-sub">Orbital congestion and collision risk explorer</div>
            <p class="hero-description">
                Explore Earth's orbital environment, find the most crowded
                regions and see which objects are likely to appear on
                close-approach lists.
            </p>
            <div class="hero-note"><span class="note-icon">✦</span>Mapping the space around our planet.</div>
        </div>
        """)

    with right:
        sample = df.sample(n=min(4000, len(df)), random_state=1)
        components.html(make_globe_html(make_globe(sample)), height=650, scrolling=False)

    html('<div class="section-heading"><span>MISSION OVERVIEW</span><div class="heading-line"></div></div>')

    c1, c2, c3 = st.columns(3, gap="medium")
    metrics = [
        (c1, "◈", f"{n_objects:,}", "OBJECTS TRACKED", "cyan"),
        (c2, "◎", f"{n_zones:,}", "CROWDED ZONES", "green"),
        (c3, "△", f"{n_flagged:,}", "ON CLOSE-APPROACH LISTS", "amber"),
    ]
    for col, symbol, number, label, color in metrics:
        with col:
            html(f"""
            <div class="metric-card {color}">
                <div class="metric-symbol">{symbol}</div>
                <div class="metric-number">{number}</div>
                <div class="metric-label">{label}</div>
            </div>
            """)

    html("""
    <div class="data-disclaimer"><span>ⓘ</span>
        Orbital heights and tilts come from the project dataset. The position of each
        object around its orbit is random, because the catalog has no live positions.
    </div>
    """)

    with st.expander("Explore satellite catalog"):
        st.dataframe(
            df[["OBJECT_NAME", "PERIGEE", "INCLINATION", "CROWDING", "CLUSTER", "RISK_PROB", "RISK"]].head(10),
            use_container_width=True,
            hide_index=True,
        )

with tab2:
    st.markdown("## Risk Checker")
    st.caption("Investigate individual orbital objects and their risk indicators.")
    st.info("Risk Checker interface is under development.")

with tab3:
    st.markdown("## Ask Mission Control")
    st.caption("Explore orbital data through an AI-powered assistant.")
    st.info("Mission Control interface is under development.")

with tab4:
    st.markdown("## Model Lab")
    st.caption("Explore machine learning performance and evaluation.")
    st.info("Model Lab interface is under development.")