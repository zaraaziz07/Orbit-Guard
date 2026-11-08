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

st.dataframe(df[["OBJECT_NAME", "PERIGEE", "INCLINATION", "CROWDING", "CLUSTER", "RISK"]].head(10))