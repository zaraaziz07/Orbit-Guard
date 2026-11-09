from globe import make_globe
import streamlit as st
from data_loader import load_data

st.set_page_config(page_title="OrbitGuard", page_icon="🛰️", layout="wide")

with open("style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

df = load_data()
n_objects = len(df)
n_flagged = int(df["FLAGGED"].sum())
n_zones = df.loc[df["CLUSTER"] != "Noise", "CLUSTER"].nunique()

st.title("OrbitGuard")
st.caption("Orbital congestion and collision risk explorer")

c1, c2, c3 = st.columns(3)
cards = [
    (c1, f"{n_objects:,}", "Objects tracked"),
    (c2, f"{n_zones}", "Crowded zones (placeholder)"),
    (c3, f"{n_flagged:,}", "Objects on close approach lists"),
]
for col, number, label in cards:
    col.markdown(
        f"<div class='card'><div class='big-number'>{number}</div>{label}</div>",
        unsafe_allow_html=True,
    )

tab1, tab2, tab3, tab4 = st.tabs(["Orbit Map", "Risk Checker", "Ask Mission Control", "Model Lab"])

with tab1:
    st.subheader("Where Earth orbit is crowded")
    sample = df.sample(4000, random_state=1)
    st.plotly_chart(make_globe(sample), use_container_width=True)
    st.caption("Heights and tilts come from the catalog. The position around each ring is random, because the catalog has no live positions.")
    st.dataframe(df[["OBJECT_NAME", "PERIGEE", "INCLINATION", "CROWDING", "CLUSTER", "RISK"]].head(10))

with tab2:
    st.subheader("Risk Checker")
    st.info("Object dropdown, risk gauge and 5 neighbours will go here.")

with tab3:
    st.subheader("Ask Mission Control")
    st.info("The Gemini chat will go here.")

with tab4:
    st.subheader("Model Lab")
    st.info("Part 2 evaluation images will go here.")