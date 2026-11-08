import numpy as np
import pandas as pd
import streamlit as st

USE_FAKE_ML = True   # set to False when Part 2 gives real CLUSTER and RISK

@st.cache_data
def load_data():
    df = pd.read_csv("data/labeled.csv")
    if USE_FAKE_ML:
        rng = np.random.default_rng(42)
        crowd = np.log1p(df["CROWDING"]) / np.log1p(df["CROWDING"].max())
        noise = rng.normal(0, 0.05, len(df))
        df["RISK"] = np.clip(0.6 * crowd + 0.3 * df["FLAGGED"] + noise, 0, 1)
        zone = ("Zone " + df["ALT_BIN"].astype(int).astype(str)
                + "km / " + df["INC_BIN"].astype(int).astype(str) + "deg")
        df["CLUSTER"] = np.where(df["CROWDING"] > 500, zone, "Noise")
    return df