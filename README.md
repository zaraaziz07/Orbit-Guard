<!--
  OrbitGuard — Orbital Intelligence
  Project documentation
-->

<div align="center">

# 🛰️ OrbitGuard

### Orbital Congestion & Close-Approach Risk Explorer

**Turning satellite-catalog data and machine learning into an interactive view of Earth's crowded orbital environment.**

[![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Built%20with-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Plotly](https://img.shields.io/badge/Visualizations-Plotly-3F4F75?logo=plotly&logoColor=white)](https://plotly.com/python/)
[![scikit--learn](https://img.shields.io/badge/ML-scikit--learn-F7931E?logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
[![License](https://img.shields.io/badge/License-Not%20specified-lightgrey)](#license)

<br/>

[Explore the Repository](https://github.com/zaraaziz07/Orbit-Guard)
&nbsp; • &nbsp;
[Deploy with Streamlit](https://share.streamlit.io/deploy?repository=zaraaziz07/Orbit-Guard&branch=main&mainModule=app.py)
&nbsp; • &nbsp;
[Report an Issue](https://github.com/zaraaziz07/Orbit-Guard/issues)

<br/>

<img src="assets/OrbitMap.png" alt="OrbitGuard — interactive orbital map dashboard" width="92%"/>

<sub>Explore the orbital environment, inspect satellite objects, and investigate model-based risk indicators.</sub>

</div>

---

## ✨ What is OrbitGuard?

OrbitGuard is an interactive **space situational awareness** dashboard built with Python and Streamlit. It explores satellite-catalog data to make orbital congestion and close-approach listing indicators easier to understand.

The application brings data exploration, machine-learning outputs, orbital-neighbour analysis, and an AI-assisted explanation interface into one place. A rotating 3D Earth visualization provides the entry point; dedicated workspaces let users investigate individual objects and model results.

> **Important:** OrbitGuard's risk score estimates an object's likelihood of appearing on a close-approach list. It is **not** a physical collision probability, conjunction warning, or real-time orbital prediction. The orbital visualization is a data-driven representation, not a live satellite-tracking feed.

## 🚀 Explore the application

| Workspace | What you can do |
|---|---|
| **Orbit Map** | Explore a rotating 3D Earth with satellite markers, view high-level catalog metrics, and open the satellite catalog. |
| **Risk Checker** | Search by object name or NORAD catalog ID, inspect a risk score and orbital characteristics, and find the five nearest orbital neighbours. |
| **Ask Mission Control** | Ask questions about a selected object, use suggested prompts, and receive concise explanations grounded in the selected object's data. |
| **Model Lab** | Review classification metrics, a confusion matrix, feature importance, risk-level flag rates, model comparisons, and supporting experiment figures. |

### 🪐 Orbit Map

The Orbit Map is the dashboard's visual overview. It renders Earth as a 3D Plotly surface and places satellite markers using orbital characteristics such as perigee and inclination. The globe rotates automatically and pauses while the pointer is over it.

<img src="assets/OrbitMap.png" alt="Orbit Map — rotating Earth and satellite distribution" width="100%"/>

### 🎯 Risk Checker

Find an object by name or NORAD ID and inspect its estimated close-approach listing risk. The view includes a gauge, risk category, percentile comparison, orbital density context, object details, and similar orbital neighbours.

<img src="assets/RiskChecker.png" alt="Risk Checker — object risk assessment and orbital details" width="100%"/>

### 🤖 Ask Mission Control

The AI assistant answers questions using a structured facts block for the selected object and project. It includes quick prompts for explaining risk, understanding the score, and interpreting crowded orbital regions. Gemini is used when configured; a deterministic fallback response keeps the interface useful when the model call fails.

<img src="assets/AskMissionControl.png" alt="Ask Mission Control — AI-assisted satellite information" width="100%"/>

### 🧪 Model Lab

Explore the machine-learning work behind the dashboard: test-set classification metrics, confusion matrix, feature importance, risk-level flag rates, model summaries, and experiment plots.

<img src="assets/ModelLab.png" alt="Model Lab — machine-learning metrics and model visualizations" width="100%"/>

<details>
<summary><strong>What is included in the Model Lab?</strong></summary>

- Accuracy, precision, recall, and F1 score derived from the stored Random Forest confusion matrix.
- Random Forest feature-importance visualization.
- Close-approach-list flag rates across Low, Medium, and High risk categories.
- A model comparison table covering DBSCAN, KNN neighbours, KNN classification, Random Forest, and linear regression.
- Supporting figures for DBSCAN clustering, KNN parameter selection, PCA, and regression.

The dashboard displays saved experiment results; it does not retrain every model whenever the Streamlit app is opened.

</details>

---

## 🧠 How it works

At a high level, OrbitGuard combines a prepared satellite catalog, analysis outputs, pre-trained model artifacts, and a Streamlit interface.

```mermaid
flowchart TD
    A["Satellite catalog & SOCRATES data"] --> B["Data preparation notebooks"]
    B --> C["Cleaned / engineered datasets"]
    C --> D["Clustering & machine-learning experiments"]
    D --> E["Saved results and model artifacts"]
    E --> F["Streamlit application"]
    F --> G["Orbit Map"]
    F --> H["Risk Checker"]
    F --> I["Ask Mission Control"]
    F --> J["Model Lab"]
    H --> K["Nearest-neighbour analysis"]
    I --> L["Gemini API (optional)"]
    L --> M["Grounded answer or fallback"]
```

### Risk interpretation

The application groups model scores into three display categories:

| Risk level | Score range |
|---|---:|
| Low | Below 0.30 |
| Medium | 0.30–0.60 |
| High | Above 0.60 |

These categories describe the model's close-approach-list indicator. They should not be interpreted as collision-risk thresholds.

### Machine-learning methods represented

| Method | Role in the project |
|---|---|
| **DBSCAN** | Identifies dense orbital regions and isolated objects. |
| **KNN neighbours** | Finds objects with similar scaled orbital characteristics. |
| **KNN classifier** | Classifies whether an object is flagged. |
| **Random Forest** | Predicts the close-approach-list flag and provides feature-importance values. |
| **Linear Regression** | Experiments with predicting log-transformed SOCRATES pair probability. |
| **PCA** | Provides a lower-dimensional view of the feature space. |

---

## 🛠️ Technology stack

<div align="center">

| Area | Technologies |
|---|---|
| Application | Python, Streamlit |
| Data handling | Pandas, NumPy |
| Machine learning | scikit-learn, Joblib / serialized model artifacts |
| Interactive charts | Plotly |
| Image processing | Pillow |
| AI assistant | Google Gemini API via `google-genai` |
| Data exploration | Jupyter Notebook |
| UI styling | Custom CSS, Streamlit components |

</div>

### Key dependencies

The complete dependency list is maintained in [`requirements.txt`](requirements.txt).

- **streamlit** — dashboard, tabs, controls, chat interface, and data display.
- **pandas / numpy** — catalog loading, filtering, feature preparation, and calculations.
- **scikit-learn** — scaling, nearest-neighbour analysis, and machine-learning workflows.
- **plotly** — interactive 3D globe, gauges, and analytical charts.
- **google-genai** — optional Gemini-powered Mission Control assistant.
- **pillow** — Earth texture processing for the globe.
- **matplotlib** — supporting analysis and notebook visualizations.
- **requests / beautifulsoup4** — data collection and scraping workflows.

---

## 📁 Repository structure

```text
Orbit-Guard/
│
├── app.py                         # Main Streamlit application and four workspaces
├── ai_assistant.py                # Gemini assistant, prompt rules, facts and fallback
├── data_loader.py                 # Cached loading and preparation of app data
├── globe.py                       # 3D Earth, orbital coordinates and rotation HTML
├── risk_tools.py                  # Risk charts, metrics and nearest-neighbour logic
├── style.css                      # Custom dark, space-inspired interface
├── requirements.txt               # Python dependencies
│
├── .streamlit/
│   └── config.toml                # Streamlit theme configuration
│
├── assets/
│   ├── OrbitMap.png               # Orbit Map screenshot
│   ├── RiskChecker.png            # Risk Checker screenshot
│   ├── AskMissionControl.png      # Mission Control screenshot
│   ├── ModelLab.png               # Model Lab screenshot
│   ├── earth.jpg                  # Earth texture used by the globe
│   ├── satellite_left.png         # Decorative satellite artwork
│   └── satellite_right.png        # Decorative satellite artwork
│
├── data/
│   ├── Satcat_clean.csv           # Cleaned satellite catalog
│   ├── labeled.csv                # Labeled data for analysis
│   ├── orbitguard_results.csv     # Prepared results consumed by the app
│   ├── socrates_pairs.csv         # SOCRATES close-approach pair data
│   └── socrates_pairs_2026-11-18.csv
│
├── models/
│   ├── *.pkl                      # Saved classifiers, scalers and feature metadata
│   └── images/                    # Model evaluation and dimensionality-reduction plots
│
├── figures/                       # EDA and regression figures
│
└── notebooks/
    ├── 01_data_cleaning.ipynb      # Satellite catalog cleaning
    ├── 02_socrates_scraping.ipynb  # SOCRATES data collection/preparation
    ├── 03_eda.ipynb                # Exploratory data analysis
    ├── 04_models.ipynb             # Clustering and classification experiments
    └── 04_regression.ipynb         # Regression experiments
```

---

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/zaraaziz07/Orbit-Guard.git
cd Orbit-Guard
```

### 2. Create and activate a virtual environment

**Windows (PowerShell)**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure the optional Gemini assistant

Mission Control uses the Google Gemini API. To enable live AI-generated answers, create:

```text
.streamlit/secrets.toml
```

Add your API key:

```toml
GEMINI_API_KEY = "your_google_gemini_api_key"
```

Keep this file private. It is excluded from Git through `.gitignore`. **Never commit API keys or other credentials.**

If no valid key is configured, or the Gemini request fails, Mission Control falls back to a short response based on the selected object's stored facts.

### 5. Run OrbitGuard

```bash
streamlit run app.py
```

Streamlit will print a local URL (usually `http://localhost:8501`) in the terminal. Open it in your browser.

---

## 🧭 Using OrbitGuard

1. **Open Orbit Map** to get an overview of the orbital catalog and explore the rotating globe.
2. **Open Risk Checker** and search by satellite/object name or NORAD ID.
3. **Select a result** to view its risk score, orbital parameters, crowding context, and nearest orbital neighbours.
4. **Open Ask Mission Control**, select an object, and ask a question or choose one of the suggested prompts.
5. **Open Model Lab** to inspect the evaluation metrics, model comparisons, and experiment figures.

<details>
<summary><strong>Example questions for Mission Control</strong></summary>

- Explain this object's risk score in simple words.
- What does the score mean, and what does it not mean?
- Why is this object's orbital zone crowded?
- How do this object's perigee and inclination compare with its neighbours?

</details>

---

## 📊 Data, models & interpretation

OrbitGuard's repository contains the prepared data files, analysis notebooks, saved model artifacts, and figures used by the dashboard. The main application loads `data/orbitguard_results.csv`; the notebooks document the broader cleaning, exploratory analysis, SOCRATES preparation, model experiments, and regression workflow.

A few interpretation details matter:

- **Not live tracking:** the dashboard uses repository data and saved results. It does not continuously ingest live satellite positions.
- **Not a collision probability:** a high listing score does not mean that a collision is likely or imminent.
- **Model limitations:** the assistant's own facts block describes the scores as model-derived indicators and notes that most scores come from a model trained on 80% of the same object set.
- **Evaluation matters:** class imbalance makes accuracy alone insufficient. Review precision, recall, and F1 alongside the confusion matrix.
- **Saved results:** the Model Lab reports stored experiment outputs. Re-running notebooks may produce different results depending on data and training settings.

---

## 🖼️ Screenshots

All four application screenshots are stored in the repository and embedded above. Open any image directly:

| Screen | Screenshot |
|---|---|
| Orbit Map | [assets/OrbitMap.png](assets/OrbitMap.png) |
| Risk Checker | [assets/RiskChecker.png](assets/RiskChecker.png) |
| Ask Mission Control | [assets/AskMissionControl.png](assets/AskMissionControl.png) |
| Model Lab | [assets/ModelLab.png](assets/ModelLab.png) |

---

## ☁️ Deployment

OrbitGuard is structured as a Streamlit application with `app.py` as its entry point.

### Deploy to Streamlit Community Cloud

1. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/).
2. Select **Create app** and connect your GitHub account if prompted.
3. Choose the `zaraaziz07/Orbit-Guard` repository.
4. Select the `main` branch and set the main file path to `app.py`.
5. Add `GEMINI_API_KEY` under the app's **Secrets** settings if you want the AI assistant enabled.
6. Deploy and wait for the build to complete.

[![Deploy to Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io/deploy?repository=zaraaziz07/Orbit-Guard&branch=main&mainModule=app.py)

> **Live application URL:** Add your deployed Streamlit URL here once the app is published. A deployment link cannot be confirmed from the repository contents currently available.

---

## 🔐 Configuration & troubleshooting

<details>
<summary><strong>Gemini assistant does not answer with AI-generated text</strong></summary>

- Confirm that `.streamlit/secrets.toml` exists locally.
- Check that the key is named exactly `GEMINI_API_KEY`.
- Verify that the API key is active and has available quota.
- On Streamlit Community Cloud, add the key in the app's Secrets settings rather than committing a secrets file.

The app includes a fallback response when Gemini is unavailable.

</details>

<details>
<summary><strong>Application cannot find its data or image files</strong></summary>

Run Streamlit from the repository root (the directory containing `app.py`). The application uses relative paths such as `data/orbitguard_results.csv` and `assets/earth.jpg`.

</details>

<details>
<summary><strong>Dependency or environment issues</strong></summary>

Activate the intended virtual environment, then run:

```bash
python -m pip install -r requirements.txt
```

If installation still fails, check that the Python version supported by the installed package releases is being used.

</details>

---

## 🗺️ Future directions

Potential extensions for the project include:

- Integrating regularly refreshed orbital elements and clearly timestamped data updates.
- Adding time-aware orbit propagation and validated conjunction-analysis workflows.
- Improving model evaluation with leakage checks, temporal validation, calibration, and more robust baselines.
- Adding exportable object reports and richer filtering for the satellite catalog.
- Expanding the Mission Control assistant with source references and additional safeguards.

These are possible next steps, not claims about functionality already implemented.

---

## 🤝 Contributing

Suggestions, bug reports, and improvements are welcome.

1. Fork the repository.
2. Create a feature branch: `git checkout -b feature/your-feature`.
3. Commit your changes: `git commit -m "Add your feature"`.
4. Push the branch: `git push origin feature/your-feature`.
5. Open a pull request.

For bugs or feature ideas, use [GitHub Issues](https://github.com/zaraaziz07/Orbit-Guard/issues).

## 📄 License

No license file was present in the repository when this README was prepared. Unless a license is added, the project should not be assumed to grant permission for reuse, modification, or redistribution.

---

<div align="center">

**OrbitGuard — Explore the orbital environment. Understand the signals.**

Built with Python, data science, and a little space curiosity. 🚀

[Back to top](#-orbitguard)

</div>
