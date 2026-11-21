import streamlit as st
import streamlit.components.v1 as components
from ai_assistant import ask_mission_control, build_facts

from globe import make_globe, make_globe_html
from data_loader import load_data
from html import escape as html_escape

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

tab1, tab2, tab3, tab4 = st.tabs([
    "◉  Orbit Map", "⌖  Risk Checker", "✧  Ask Mission Control", "▤  Model Lab"
])

with tab1:
    left, right = st.columns([1, 1.1], gap="large", vertical_alignment="center")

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
        </div>
        """)

        c1, c2, c3 = st.columns(3, gap="small")
        metrics = [
            (c1, "◈", f"{n_objects:,}", "OBJECTS TRACKED", "cyan"),
            (c2, "◎", f"{n_zones:,}", "CROWDED ZONES", "green"),
            (c3, "△", f"{n_flagged:,}", "FLAGGED OBJECTS", "amber"),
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

    with right:
        sample = df.sample(n=min(4000, len(df)), random_state=1)
        components.html(make_globe_html(make_globe(sample)), height=560, scrolling=False)


    with st.expander("Explore satellite catalog"):
        st.dataframe(
            df[["OBJECT_NAME", "NORAD_CAT_ID", "OBJECT_TYPE", "PERIGEE", "INCLINATION",
                "CROWDING", "CLUSTER", "RISK_PROB", "RISK"]],
            use_container_width=True,
            hide_index=True,
            height=320,
        )

with tab2:
    st.markdown("## Risk Checker")
    st.caption("Investigate individual orbital objects and their risk indicators.")
    st.info("Risk Checker interface is under development.")



with tab3:
    chat_col, facts_col = st.columns([1.6, 1], gap="large")

    with chat_col:
        st.markdown("## Ask Mission Control")
        st.caption("Ask about an object. The assistant uses the information shown on the right.")


    with facts_col:
        search = st.text_input(
            "Search an object (name or NORAD ID)",
            key="mc_search"
        )

        if search:
            hits = df[
                df["OBJECT_NAME"].str.contains(
                    search, case=False, na=False
                )
                | (df["NORAD_CAT_ID"].astype(str) == search.strip())
            ]
        else:
            hits = df.sort_values("RISK_PROB", ascending=False)

        hits = hits.head(50)

        facts = None

        if hits.empty:
            st.warning("No object found.")

        else:
            pick = st.selectbox(
                "Matching objects",
                hits.index,
                format_func=lambda i: (
                    f"{hits.loc[i, 'OBJECT_NAME']} "
                    f"({hits.loc[i, 'NORAD_CAT_ID']})"
                ),
                key="mc_pick",
            )

            facts = build_facts(df.loc[pick], df)
            o = facts["object"]

            risk_score = float(o["risk_score"])
            risk_width = max(0, min(100, risk_score * 100))

            risk_color = {
                "Low": "#34D399",
                "Medium": "#FBBF24",
                "High": "#FB7185"
            }.get(o["risk_level"], "#38BDF8")

            html(f"""
            <div style="
                background: linear-gradient(145deg, #101B2C, #0B1422);
                border: 1px solid rgba(120,160,200,0.2);
                border-radius: 16px;
                padding: 20px;
                margin-top: 12px;
            ">
                <div style="font-size:11px; letter-spacing:2px;
                            color:#8DA5C2; margin-bottom:12px;">
                    SELECTED OBJECT INTELLIGENCE
                </div>

                <div style="font-size:20px; font-weight:700;
                            color:#F1F5F9; margin-bottom:5px;">
                    {html_escape(o["name"])}
                </div>

                <div style="font-size:12px; color:#8DA5C2;">
                    NORAD ID: {o["norad_id"]} ·
                    {html_escape(o["type"])}
                </div>

                <div style="margin-top:22px; padding:15px;
                            background:rgba(255,255,255,0.035);
                            border-radius:12px;">
                    <div style="display:flex; justify-content:space-between;
                                align-items:center;">
                        <span style="color:#A9B9CC; font-size:13px;">
                            Close-Approach Listing Score
                        </span>
                        <span style="color:{risk_color}; font-size:12px;
                                     font-weight:700;">
                            {html_escape(o["risk_level"].upper())}
                        </span>
                    </div>

                    <div style="font-size:30px; font-weight:700;
                                color:#F8FAFC; margin:5px 0 10px;">
                        {risk_score:.1%}
                    </div>

                    <div style="height:6px; background:#26364A;
                                border-radius:10px; overflow:hidden;">
                        <div style="height:100%; width:{risk_width}%;
                                    background:{risk_color};
                                    border-radius:10px;">
                        </div>
                    </div>
                </div>

                <div style="display:grid; grid-template-columns:1fr 1fr;
                            gap:16px; margin-top:20px;">

                    <div>
                        <div style="color:#8195AD; font-size:11px;">PERIGEE</div>
                        <div style="color:#E2E8F0; font-weight:600;">
                            {o["perigee_km"]:,.1f} km
                        </div>
                    </div>

                    <div>
                        <div style="color:#8195AD; font-size:11px;">APOGEE</div>
                        <div style="color:#E2E8F0; font-weight:600;">
                            {o["apogee_km"]:,.1f} km
                        </div>
                    </div>

                    <div>
                        <div style="color:#8195AD; font-size:11px;">INCLINATION</div>
                        <div style="color:#E2E8F0; font-weight:600;">
                            {o["inclination_deg"]:.2f}°
                        </div>
                    </div>

                    <div>
                        <div style="color:#8195AD; font-size:11px;">CROWDING</div>
                        <div style="color:#E2E8F0; font-weight:600;">
                            {o["crowding_objects_in_same_box"]:,} objects
                        </div>
                    </div>

                    <div>
                        <div style="color:#8195AD; font-size:11px;">OBJECT AGE</div>
                        <div style="color:#E2E8F0; font-weight:600;">
                            {o["age_years"]} years
                        </div>
                    </div>

                    <div>
                        <div style="color:#8195AD; font-size:11px;">
                            CLOSE-APPROACH LIST
                        </div>
                        <div style="color:#E2E8F0; font-weight:600;">
                            {"Yes" if o["on_close_approach_list"] else "No"}
                        </div>
                    </div>
                </div>

                <div style="margin-top:18px; padding-top:14px;
                            border-top:1px solid rgba(120,160,200,0.2);">
                    <div style="font-size:11px; color:#8195AD;">
                        ORBITAL ZONE
                    </div>
                    <div style="color:#38BDF8; font-weight:600; margin-top:4px;">
                        {html_escape(o["zone"])}
                    </div>
                </div>

                <div style="font-size:11px; color:#8DA5C2;
                            margin-top:16px; line-height:1.5;">
                    This score estimates the chance of appearing on a
                    close-approach list. It is NOT a collision probability.
                </div>
            </div>
            """)

    with chat_col:
        if "chat" not in st.session_state:
            st.session_state.chat = []

        box = st.container(height=400)

        for role, message in st.session_state.chat:
            box.chat_message(role).write(message)

        b1, b2, b3, b4 = st.columns([1, 1, 1, 0.65])

        quick = None

        if b1.button("Explain risk", use_container_width=True):
            quick = "Explain this object's risk score in simple words."

        if b2.button("Score meaning", use_container_width=True):
            quick = "What does the risk score mean, and what does it not mean?"

        if b3.button("Crowded zone", use_container_width=True):
            quick = "Why is this object's orbital zone crowded?"

        if b4.button("Clear", use_container_width=True):
            st.session_state.chat = []
            st.rerun()

        typed = st.chat_input(
            "Ask Mission Control about the selected object"
        )

        question = typed or quick

        if question and facts is not None:
            history = "\n".join(
                f"{r}: {t}" for r, t in st.session_state.chat[-4:]
            )

            st.session_state.chat.append(("user", question))

            with st.spinner("Mission Control is analyzing your question..."):
                answer = ask_mission_control(question, facts, history)

            st.session_state.chat.append(("assistant", answer))
            st.rerun()

        elif question and facts is None:
            st.warning("Please select a valid object first.")



with tab4:
    st.markdown("## Model Lab")
    st.caption("Explore machine learning performance and evaluation.")
    st.info("Model Lab interface is under development.")