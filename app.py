import streamlit as st
import streamlit.components.v1 as components
from ai_assistant import ask_mission_control, build_facts

from globe import make_globe, make_globe_html
from data_loader import load_data
from html import escape as html_escape

import pandas as pd
from risk_tools import (
    LEVEL_COLORS, MODEL_RESULTS, SUMMARY_ROWS, confusion_fig, flag_rate_fig,
    gauge_fig, get_neighbours, importance_fig, metrics_from_cm, show_image,
)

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
    st.caption(
        "Search and analyse orbital objects to understand their "
        "close-approach listing risk and orbital characteristics."
    )

    # SEARCH AREA
    search_col, select_col = st.columns([1, 1.35], gap="large")

    with search_col:
        rc_search = st.text_input(
            "Search by name or NORAD ID",
            key="rc_search",
            placeholder="e.g. STARLINK or 25544",
        )

    if rc_search:
        rc_hits = df[
            df["OBJECT_NAME"].str.contains(
                rc_search, case=False, na=False, regex=False
            )
            | (df["NORAD_CAT_ID"].astype(str) == rc_search.strip())
        ]
    else:
        rc_hits = df.sort_values("RISK_PROB", ascending=False)

    rc_hits = rc_hits.head(50)

    with select_col:
        if not rc_hits.empty:
            rc_pick = st.selectbox(
                "Choose an orbital object",
                rc_hits.index,
                format_func=lambda i: (
                    f"{rc_hits.loc[i, 'OBJECT_NAME']} "
                    f"({rc_hits.loc[i, 'NORAD_CAT_ID']})"
                ),
                key="rc_pick",
            )
        else:
            rc_pick = None
            st.selectbox(
                "Choose an orbital object",
                ["No matching objects"],
                disabled=True,
                key="rc_pick_empty",
            )

    st.divider()

    if rc_pick is None:
        st.warning("No matching object found. Try another search.")

    else:
        obj = df.loc[rc_pick]
        score = float(obj["RISK_PROB"])
        level = str(obj["RISK"])
        color = LEVEL_COLORS.get(level, "#38BDF8")
        higher_than = float((df["RISK_PROB"] < score).mean())
        dense = obj["CROWDING"] >= df["CROWDING"].quantile(0.75)

        st.markdown("### Risk assessment")

        gauge_col, details_col = st.columns(
            [0.9, 1.5], gap="large"
        )

        # RISK GAUGE CARD
        with gauge_col:
            with st.container(border=True):
                st.markdown("#### Risk score")
                st.caption("Estimated close-approach listing likelihood")

                st.plotly_chart(
                    gauge_fig(score, level),
                    use_container_width=True,
                    config={"displayModeBar": False},
                )

                html(f"""
                <div style="text-align:center; padding:2px 0 14px;">
                    <span style="
                        display:inline-block;
                        padding:6px 16px;
                        border-radius:20px;
                        border:1px solid {color};
                        color:{color};
                        font-size:12px;
                        font-weight:700;
                        letter-spacing:1px;">
                        {html_escape(level.upper())} RISK
                    </span>
                    <div style="
                        color:#94A3B8;
                        font-size:12px;
                        margin-top:12px;
                        line-height:1.5;">
                        Higher than <b style="color:#E2E8F0;">
                        {higher_than:.0%}</b> of tracked objects
                    </div>
                </div>
                """)

                if dense:
                    html(f"""
                    <div style="
                        padding:12px 14px;
                        border-radius:10px;
                        background:rgba(251,113,133,0.08);
                        border:1px solid rgba(251,113,133,0.28);
                        color:#FDA4AF;
                        font-size:12px;
                        line-height:1.6;">
                        <b style="font-size:13px;">
                            High-density orbital region
                        </b><br>
                        {int(obj["CROWDING"]):,} objects share this
                        altitude and inclination box.
                    </div>
                    """)
                else:
                    html(f"""
                    <div style="
                        padding:12px 14px;
                        border-radius:10px;
                        background:rgba(52,211,153,0.07);
                        border:1px solid rgba(52,211,153,0.25);
                        color:#6EE7B7;
                        font-size:12px;
                        line-height:1.6;">
                        <b style="font-size:13px;">
                            Lower-density orbital region
                        </b><br>
                        {int(obj["CROWDING"]):,} objects share this
                        orbital box.
                    </div>
                    """)
                # INTERPRETATION
            st.caption(
                            "Note: The listing score estimates the likelihood of appearing "
                            "on a close-approach list. It is not a direct collision probability."
                        )
        # OBJECT DETAILS CARD
        with details_col:
            with st.container(border=True):
                st.markdown("#### Object details")

                st.markdown(
                    f"### {html_escape(str(obj['OBJECT_NAME']))}"
                )

                st.caption(
                    f"NORAD ID: {int(obj['NORAD_CAT_ID'])}  ·  "
                    f"{html_escape(str(obj['OBJECT_TYPE']))}"
                )

                st.markdown("**Orbital characteristics**")

                d1, d2, d3 = st.columns(3, gap="medium")

                d1.metric("Perigee", f"{obj['PERIGEE']:,.1f} km")
                d2.metric("Apogee", f"{obj['APOGEE']:,.1f} km")
                d3.metric("Inclination", f"{obj['INCLINATION']:.2f}°")

                st.markdown("---")
                st.markdown("**Object information**")

                d4, d5, d6 = st.columns(3, gap="medium")

                d4.metric("Age", f"{int(obj['AGE'])} years")
                d5.metric("Size", str(obj["SIZE"]))
                d6.metric(
                    "Close-approach list",
                    "Yes" if obj["FLAGGED"] == 1 else "No",
                )
            
                st.markdown("---")

                st.markdown(
                    f"""
                    <div style="
                        display:flex;
                        justify-content:space-between;
                        align-items:center;
                        padding:3px 0;">
                        <span style="color:#94A3B8;font-size:13px;">
                            Orbital zone
                        </span>
                        <span style="
                            color:#38BDF8;
                            font-weight:600;
                            font-size:13px;">
                            {html_escape(str(obj['CLUSTER']))}
                        </span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

           

        st.markdown("---")

        # NEAREST ORBITAL NEIGHBOURS
        st.markdown("### Nearest orbital neighbours")

        st.caption(
            "Objects with similar perigee, apogee, inclination and "
            "eccentricity. Lower orbital distance indicates greater similarity."
        )

        with st.container(border=True):
            neighbours = get_neighbours(df, rc_pick)

            st.dataframe(
                neighbours,
                use_container_width=True,
                hide_index=True,
                height=245,
            )
        # INTERPRETATION
        st.caption(
                    "Note: The listing score estimates the likelihood of appearing "
                    "on a close-approach list. It is not a direct collision probability."
                )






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
    st.caption("Results from the machine learning part, measured on a held-out test set.")
 
    acc, prec, rec, f1 = metrics_from_cm(MODEL_RESULTS["cm"])
    m_cols = st.columns(4, gap="small")
    m_cards = [
        ("◎", f"{acc:.3f}", "ACCURACY", "cyan"),
        ("△", f"{prec:.3f}", "PRECISION", "amber"),
        ("◈", f"{rec:.3f}", "RECALL", "green"),
        ("✦", f"{f1:.3f}", "F1 SCORE", "cyan"),
    ]
    for col, (symbol, number, label, cls) in zip(m_cols, m_cards):
        with col:
            html(f"""
            <div class="metric-card {cls}">
                <div class="metric-symbol">{symbol}</div>
                <div class="metric-number">{number}</div>
                <div class="metric-label">{label}</div>
            </div>
            """)
 
    st.caption(
        f"Random Forest on 6,296 held-out objects. 5-fold cross-validation F1: "
        f"{MODEL_RESULTS['cv_f1_mean']:.3f} ± {MODEL_RESULTS['cv_f1_std']:.3f}. "
        f"Only about 19% of objects are flagged, so always guessing 'not flagged' would score "
        f"{MODEL_RESULTS['baseline_accuracy']:.3f} accuracy. For that reason recall and F1 matter more here: "
        f"the forest finds {rec:.0%} of flagged objects, but about {1 - prec:.0%} of its flags are false alarms."
    )
 
    g1, g2 = st.columns(2, gap="large")
    with g1:
        st.plotly_chart(confusion_fig(MODEL_RESULTS["cm"]), use_container_width=True)
    with g2:
        st.plotly_chart(importance_fig(MODEL_RESULTS["importance"]), use_container_width=True)
 
    g3, g4 = st.columns(2, gap="large")
    with g3:
        st.plotly_chart(
            flag_rate_fig(MODEL_RESULTS["flag_rate"], MODEL_RESULTS["level_counts"]),
            use_container_width=True,
        )
        st.caption("Scores were calculated for all objects, including most the model trained on, "
                   "so this chart is optimistic. The test results above are the honest ones.")
    with g4:
        st.markdown("##### What each model does")
        st.dataframe(
            pd.DataFrame(SUMMARY_ROWS, columns=["Model", "Task", "Setting", "Result"]),
            use_container_width=True,
            hide_index=True,
        )
 
    st.markdown("##### More figures")
    view = st.radio(
        "Figure",
        ["Crowded zones", "KNN and K", "PCA", "Regression"],
        horizontal=True,
        label_visibility="collapsed",
    )
    if view == "Crowded zones":
        i1, i2 = st.columns(2, gap="large")
        with i1:
            show_image("orbit_map.png", "DBSCAN zones: inclination against perigee")
        with i2:
            show_image("k_distance.png", "k-distance plot used to choose eps = 0.15")
    elif view == "KNN and K":
        show_image("knn_accuracy_vs_k.png", "KNN classifier: accuracy against K")
    elif view == "PCA":
        show_image("pca.png", "PCA: two components explain 54% of the variance")
    else:
        show_image("regression_pred_vs_actual.png", "Linear regression: predicted against actual log10 probability")
        st.caption("Linear regression (minimum range and relative speed) reaches R2 0.122, against -0.001 "
                   "for the baseline, and 0.200 with a log range. The fit is weak, and we report it as it is.")