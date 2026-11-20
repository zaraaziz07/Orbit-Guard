import numpy as np
import pandas as pd
import streamlit as st

@st.cache_data
def load_data():
    df = pd.read_csv("data/orbitguard_results.csv")
    # Part 2 marks isolated objects with -1. The app uses the word "Noise".
    df["CLUSTER"] = np.where(df["CLUSTER"] == -1, "Noise", df["CLUSTER_NAME"])
    return df