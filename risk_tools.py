from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler

from data_loader import load_data

LEVEL_COLORS = {"Low": "#34D399", "Medium": "#FBBF24", "High": "#FB7185"}

# Numbers copied from the Part 2 notebook outputs (04_models.ipynb and 04_regression.ipynb).
# If Part 2 re-runs the models, update this dictionary.
MODEL_RESULTS = {
    "cm": [[3676, 1416], [250, 954]],  # rows = actual (not flagged, flagged), columns = predicted
    "cv_f1_mean": 0.536,
    "cv_f1_std": 0.009,
    "baseline_accuracy": 0.809,
    "importance": {
        "LOG_APOGEE": 0.272, "PERIGEE": 0.228, "ECCENTRICITY": 0.109, "AGE": 0.089,
        "INCLINATION": 0.078, "OBJECT_TYPE_PAY": 0.072, "LOG_CROWDING": 0.068,
        "OBJECT_TYPE_DEB": 0.037,
    },
    "flag_rate": {"Low": 0.013, "Medium": 0.162, "High": 0.544},
    "level_counts": {"Low": 15466, "Medium": 7589, "High": 8421},
}

SUMMARY_ROWS = [
    ("DBSCAN", "Find crowded zones", "eps 0.15, min_samples 15", "38 zones, 2,469 isolated objects"),
    ("KNN neighbours", "Find the 5 closest orbits", "Scaled perigee, log apogee, inclination, eccentricity", "Used in Risk Checker"),
    ("KNN classifier", "Flagged or not", "K = 21, 5-fold cross-validation", "CV accuracy 0.826, CV F1 0.490"),
    ("Random Forest", "Flagged or not", "5-fold cross-validation", "Test F1 0.534, recall 0.792"),
    ("Linear regression", "Predict log10 probability of SOCRATES pairs", "Minimum range, relative speed", "R2 0.122 (0.200 with log range)"),
]


def metrics_from_cm(cm):
    tn, fp = cm[0]
    fn, tp = cm[1]
    acc = (tp + tn) / (tp + tn + fp + fn)
    prec = tp / (tp + fp)
    rec = tp / (tp + fn)
    f1 = 2 * prec * rec / (prec + rec)
    return acc, prec, rec, f1


def _dark(fig, height):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=height,
        margin=dict(l=10, r=10, t=40, b=10),
        font=dict(color="#C9D6E6"),
    )
    return fig


def gauge_fig(score, level):
    color = LEVEL_COLORS.get(level, "#38BDF8")
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score * 100,
        number=dict(suffix="%", font=dict(size=44, color="#F1F5F9")),
        gauge=dict(
            axis=dict(range=[0, 100], tickcolor="#6F86A3"),
            bar=dict(color=color, thickness=0.28),
            bgcolor="rgba(255,255,255,0.04)",
            borderwidth=0,
            steps=[
                dict(range=[0, 30], color="rgba(52,211,153,0.25)"),
                dict(range=[30, 60], color="rgba(251,191,36,0.25)"),
                dict(range=[60, 100], color="rgba(251,113,133,0.25)"),
            ],
        ),
    ))
    return _dark(fig, 270)


def confusion_fig(cm):
    labels = ["Not flagged", "Flagged"]
    fig = go.Figure(go.Heatmap(
        z=cm, x=labels, y=labels,
        colorscale=[[0, "#0B1422"], [1, "#2FB8D6"]],
        showscale=False,
        texttemplate="%{z:,}",
        textfont=dict(size=22, color="#F1F5F9"),
        hovertemplate="Actual %{y}<br>Predicted %{x}<br>%{z:,} objects<extra></extra>",
    ))
    fig.update_layout(
        title="Confusion matrix, Random Forest (test set)",
        xaxis_title="Predicted", yaxis_title="Actual",
        yaxis_autorange="reversed",
    )
    return _dark(fig, 360)


def importance_fig(importance):
    items = sorted(importance.items(), key=lambda kv: kv[1])
    fig = go.Figure(go.Bar(
        x=[v for _, v in items], y=[k for k, _ in items], orientation="h",
        marker=dict(color="#2FB8D6"),
        text=[f"{v:.3f}" for _, v in items], textposition="outside",
    ))
    fig.update_layout(title="Feature importance, Random Forest (top 8)", xaxis_title="Importance")
    return _dark(fig, 360)


def flag_rate_fig(flag_rate, level_counts):
    levels = ["Low", "Medium", "High"]
    fig = go.Figure(go.Bar(
        x=levels, y=[flag_rate[l] * 100 for l in levels],
        marker=dict(color=[LEVEL_COLORS[l] for l in levels]),
        text=[f"{flag_rate[l]:.1%}<br>({level_counts[l]:,} objects)" for l in levels],
        textposition="outside",
    ))
    fig.update_layout(
        title="Share on a close-approach list, by risk level",
        yaxis_title="% of objects flagged", yaxis_range=[0, 70],
    )
    return _dark(fig, 360)


@st.cache_resource
def _neighbour_model():
    d = load_data()
    X = np.column_stack([
        d["PERIGEE"], np.log1p(d["APOGEE"]), d["INCLINATION"], d["ECCENTRICITY"],
    ])
    Xs = StandardScaler().fit_transform(X)
    nn = NearestNeighbors(n_neighbors=6).fit(Xs)
    return nn, Xs


def get_neighbours(df, label, k=5):
    # Same recipe as Part 2: scaled perigee, log apogee, inclination, eccentricity.
    nn, Xs = _neighbour_model()
    pos = df.index.get_loc(label)
    dist, idx = nn.kneighbors(Xs[[pos]])
    keep = idx[0] != pos
    ids, d = idx[0][keep][:k], dist[0][keep][:k]
    out = df.iloc[ids][["OBJECT_NAME", "NORAD_CAT_ID", "OBJECT_TYPE", "PERIGEE", "INCLINATION", "CLUSTER"]].copy()
    out["DISTANCE"] = d.round(3)
    return out.reset_index(drop=True)


def show_image(name, caption=None):
    for folder in ("models/images", "figures", "assets"):
        p = Path(folder) / name
        if p.exists():
            st.image(str(p), caption=caption, use_container_width=True)
            return
    st.info(f"Image {name} was not found in models/images/ or figures/.")