<div align="center">

# 🛰️ ORBITGUARD

### SPACE SITUATIONAL AWARENESS • ORBITAL INTELLIGENCE

**Explore Earth's crowded orbital environment. Understand orbital patterns. Investigate close-approach indicators.**

<br/>

<a href="https://orbit-guard-tfyuemwqg6kmis98kvuphr.streamlit.app/">
  <img src="https://img.shields.io/badge/🚀_LAUNCH_LIVE_DEMO-Visit_OrbitGuard-16A6C7?style=for-the-badge&labelColor=101827" alt="Launch OrbitGuard live demo"/>
</a>
&nbsp;
<a href="https://github.com/zaraaziz07/Orbit-Guard">
  <img src="https://img.shields.io/badge/VIEW_SOURCE-GitHub-202B3C?style=for-the-badge&logo=github&logoColor=white" alt="View source on GitHub"/>
</a>

<br/><br/>

<img src="assets/OrbitMap.png" alt="OrbitGuard — interactive orbital map" width="100%"/>

<br/>

<img src="https://img.shields.io/badge/Python-3.x-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python"/>
<img src="https://img.shields.io/badge/Streamlit-App-FF4B4B?style=flat-square&logo=streamlit&logoColor=white" alt="Streamlit"/>
<img src="https://img.shields.io/badge/Plotly-3D_Visuals-3F4F75?style=flat-square&logo=plotly&logoColor=white" alt="Plotly"/>
<img src="https://img.shields.io/badge/scikit--learn-Machine_Learning-F7931E?style=flat-square&logo=scikitlearn&logoColor=white" alt="scikit-learn"/>
<img src="https://img.shields.io/badge/Google_Gemini-AI_Assistant-8E75B2?style=flat-square&logo=googlegemini&logoColor=white" alt="Google Gemini"/>

<br/>

*An interactive data-science project bringing satellite catalog analysis, machine learning, orbital visualisation, and AI-assisted exploration together.*

</div>

---

## ✦ Mission briefing

OrbitGuard is a **space situational awareness dashboard** built with Python and Streamlit. It uses prepared satellite-catalog data and machine-learning outputs to help explore orbital congestion and identify objects with elevated close-approach-list scores.

Rather than presenting raw data alone, OrbitGuard turns the analysis into an interactive experience: a rotating 3D Earth, searchable object intelligence, orbital-neighbour insights, an AI assistant, and a model evaluation workspace.

<table>
<tr>
<td width="25%" align="center">
<h3>🌍</h3>
<strong>Orbit Map</strong><br/>
<sub>Explore the orbital landscape</sub>
</td>
<td width="25%" align="center">
<h3>🎯</h3>
<strong>Risk Checker</strong><br/>
<sub>Investigate individual objects</sub>
</td>
<td width="25%" align="center">
<h3>🤖</h3>
<strong>Mission Control</strong><br/>
<sub>Ask questions about the data</sub>
</td>
<td width="25%" align="center">
<h3>🧪</h3>
<strong>Model Lab</strong><br/>
<sub>Explore model performance</sub>
</td>
</tr>
</table>

> **A note on interpretation:** OrbitGuard's risk score estimates the likelihood of an object appearing on a close-approach list. It is **not a collision probability**, a conjunction warning, or a real-time orbital prediction. The displayed orbital positions are a data-driven visualisation, not live satellite tracking.

## ✧ Explore the experience

### 01 — Orbit Map
<sub>THE BIG PICTURE</sub>

Explore a rotating 3D Earth surrounded by satellite markers. Orbital positions are generated from catalog characteristics such as perigee and inclination. Hovering over the globe pauses its rotation.

<img src="assets/OrbitMap.png" alt="Orbit Map dashboard" width="100%"/>

### 02 — Risk Checker
<sub>OBJECT-LEVEL INTELLIGENCE</sub>

Search for an object by name or NORAD catalog ID. Inspect its close-approach-list score, risk category, orbital characteristics, crowding context, and five nearest orbital neighbours.

<img src="assets/RiskChecker.png" alt="Risk Checker dashboard" width="100%"/>

### 03 — Ask Mission Control
<sub>YOUR AI-ASSISTED EXPLORATION DESK</sub>

Ask questions about a selected object in plain language. Use suggested prompts to understand its score or orbital neighbourhood. The Gemini-powered assistant is grounded in the application's structured facts; a fallback response is available if the model service is unavailable.

<img src="assets/AskMissionControl.png" alt="Ask Mission Control chat interface" width="100%"/>

### 04 — Model Lab
<sub>BEHIND THE PREDICTIONS</sub>

Explore saved model evaluation results, including classification metrics, a confusion matrix, feature importance, risk-level flag rates, model comparisons, and supporting experiment visualisations.

<img src="assets/ModelLab.png" alt="Model Lab analytics dashboard" width="100%"/>

<details>
<summary><strong>Explore the Model Lab contents</strong></summary>

- Accuracy, precision, recall, and F1 score from the stored Random Forest confusion matrix.
- Feature-importance visualisation.
- Close-approach-list flag rates across risk categories.
- A comparison of DBSCAN, KNN neighbours, KNN classification, Random Forest, and linear regression.
- Supporting figures for clustering, KNN parameter selection, PCA, and regression.

The dashboard displays saved experiment outputs; it does not retrain every model each time the app opens.

</details>

---

## ✦ Under the hood

OrbitGuard brings together data preparation, exploratory analysis, machine-learning experiments, and a Streamlit interface.

```mermaid
flowchart TD
    A["Satellite catalog + SOCRATES data"] --> B["Data cleaning & preparation"]
    B --> C["Feature engineering"]
    C --> D["Clustering & ML experiments"]
    D --> E["Saved datasets & model artifacts"]
    E --> F["OrbitGuard · Streamlit"]
    F --> G["🌍 Orbit Map"]
    F --> H["🎯 Risk Checker"]
    F --> I["🤖 Mission Control"]
    F --> J["🧪 Model Lab"]
    H --> K["Nearest orbital neighbours"]
    I --> L["Gemini API · optional"]
    L --> M["Grounded answer / fallback"]
```

### Machine-learning methods

| Technique | Purpose in OrbitGuard |
|---|---|
| **DBSCAN** | Groups dense orbital regions and identifies isolated objects. |
| **KNN neighbours** | Finds objects with similar scaled orbital characteristics. |
| **KNN classifier** | Classifies whether an object is flagged. |
| **Random Forest** | Predicts the close-approach-list flag and provides feature importance. |
| **Linear Regression** | Experiments with log-transformed SOCRATES pair probability. |
| **PCA** | Explores the feature space in reduced dimensions. |

### Understanding the displayed risk levels

| Level | Score |
|:---:|:---:|
| 🟢 **Low** | Below 0.30 |
| 🟡 **Medium** | 0.30–0.60 |
| 🔴 **High** | Above 0.60 |

These are the application's score categories, **not physical collision-risk thresholds**.

## ✦ Technology constellation

<div align="center">

| Layer | Tools |
|:---|:---|
| **Application** | Python · Streamlit |
| **Data processing** | Pandas · NumPy |
| **Machine learning** | scikit-learn · saved model artifacts |
| **Interactive visualisation** | Plotly |
| **AI assistant** | Google Gemini API · google-genai |
| **Image processing** | Pillow |
| **Research & experiments** | Jupyter Notebook |
| **Interface styling** | Custom CSS · Streamlit components |

</div>

See [`requirements.txt`](requirements.txt) for the project's dependency list.

## ✦ Project structure

```text
Orbit-Guard/
│
├── app.py                         # Main Streamlit app and workspaces
├── ai_assistant.py                # Gemini assistant and fallback logic
├── data_loader.py                 # Cached application data loading
├── globe.py                       # 3D Earth and orbital visualisation
├── risk_tools.py                  # Risk metrics, charts and neighbour tools
├── style.css                      # Custom application styling
├── requirements.txt               # Python dependencies
│
├── .streamlit/
│   └── config.toml                # Streamlit configuration
│
├── assets/                        # Screenshots and visual assets
│   ├── OrbitMap.png
│   ├── RiskChecker.png
│   ├── AskMissionControl.png
│   ├── ModelLab.png
│   ├── earth.jpg
│   └── satellite_*.png
│
├── data/                           # Prepared satellite and SOCRATES datasets
├── models/                         # Saved models and evaluation images
├── figures/                        # Analysis and regression figures
└── notebooks/                      # Data preparation and ML experiments
    ├── 01_data_cleaning.ipynb
    ├── 02_socrates_scraping.ipynb
    ├── 03_eda.ipynb
    ├── 04_models.ipynb
    └── 04_regression.ipynb
```

---

## ✦ Get OrbitGuard running locally

### 1. Clone the repository

```bash
git clone https://github.com/zaraaziz07/Orbit-Guard.git
cd Orbit-Guard
```

### 2. Create a virtual environment

**Windows · PowerShell**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS · Linux**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure Mission Control (optional)

To enable Gemini-powered answers, create a file at `.streamlit/secrets.toml`:

```toml
GEMINI_API_KEY = "your_google_gemini_api_key"
```

Keep your API key private. Add it to Streamlit Community Cloud's **Secrets** settings for the deployed app; never commit credentials to Git.

If Gemini is not configured or a request fails, Mission Control can return its built-in facts-based fallback response.

### 5. Launch

```bash
streamlit run app.py
```

Open the local URL printed in your terminal (typically `http://localhost:8501`).

---

## ✦ How to use it

1. Start at **Orbit Map** to explore the satellite distribution.
2. Open **Risk Checker** and search for an object by name or NORAD ID.
3. Select an object to inspect its score, orbital details, and nearest neighbours.
4. Open **Ask Mission Control** to ask questions about that selected object.
5. Visit **Model Lab** to explore the model evaluation and supporting experiments.

<details>
<summary><strong>Try asking Mission Control…</strong></summary>

- Explain this object's risk score in simple words.
- What does this score mean — and what does it not mean?
- Why is this object's orbital zone crowded?
- How do this object's perigee and inclination compare with its neighbours?

</details>

## ✦ Data, evaluation & limitations

- **Prepared data:** the main application reads `data/orbitguard_results.csv`; the repository also contains datasets and notebooks documenting the broader workflow.
- **Not live tracking:** the application uses repository data and saved results. It does not continuously ingest live satellite positions.
- **Not collision probability:** a high score does not mean that a collision is likely or imminent.
- **Model context:** the assistant's facts block notes that most scores come from a model trained on 80% of the same object set.
- **Class imbalance:** accuracy alone can be misleading. Precision, recall, F1, and the confusion matrix provide additional context.
- **Saved experiments:** Model Lab displays stored experiment outputs; retraining notebooks may produce different results depending on data and settings.

## ✦ Deployment

OrbitGuard is deployed on **Streamlit Community Cloud**.

<div align="center">

### Ready for launch?

<a href="https://orbit-guard-tfyuemwqg6kmis98kvuphr.streamlit.app/">
  <img src="https://img.shields.io/badge/OPEN_ORBITGUARD-Live_Application-16A6C7?style=for-the-badge&logo=streamlit&logoColor=white" alt="Open live OrbitGuard application"/>
</a>

<br/><br/>

<a href="https://orbit-guard-tfyuemwqg6kmis98kvuphr.streamlit.app/">orbit-guard-tfyuemwqg6kmis98kvuphr.streamlit.app</a>

</div>

To deploy your own instance, connect the GitHub repository to [Streamlit Community Cloud](https://share.streamlit.io/), select branch `main`, set the app entry point to `app.py`, and configure `GEMINI_API_KEY` in the app's Secrets if required.

---

## ✦ Troubleshooting

<details>
<summary><strong>Mission Control is not returning Gemini answers</strong></summary>

- Check that `.streamlit/secrets.toml` exists for local runs.
- Confirm the secret is named exactly `GEMINI_API_KEY`.
- Check that the API key is active and has available quota.
- For the deployed app, configure the key in Streamlit Community Cloud → App settings → Secrets.

The application includes a fallback response when Gemini is unavailable.

</details>

<details>
<summary><strong>Data or image files cannot be found</strong></summary>

Run Streamlit from the repository root — the directory containing `app.py`. The application uses relative paths such as `data/orbitguard_results.csv` and `assets/earth.jpg`.

</details>

<details>
<summary><strong>Dependency or environment errors</strong></summary>

Activate your virtual environment and reinstall the dependencies:

```bash
python -m pip install -r requirements.txt
```

</details>

## ✦ Future possibilities

- Regularly refreshed orbital elements with clear data timestamps.
- Time-aware orbit propagation and validated conjunction-analysis workflows.
- Stronger model evaluation with leakage checks, temporal validation, and calibration.
- Exportable object reports and richer catalog filters.
- More assistant explanations with source references and additional safeguards.

*These are potential extensions, not features currently claimed by the application.*

## ✦ Contributing

Ideas and improvements are welcome.

1. Fork the repository.
2. Create a branch: `git checkout -b feature/your-feature`.
3. Commit your changes: `git commit -m "Add your feature"`.
4. Push your branch and open a pull request.

Found an issue? [Open a GitHub Issue](https://github.com/zaraaziz07/Orbit-Guard/issues).

## ✦ License

No license file was present when this README was updated. Until a license is added, do not assume that reuse, modification, or redistribution is permitted.

---

<div align="center">

### ORBITGUARD

**Explore the orbital environment. Understand the signals.**

Built with Python, data science, and a little space curiosity. 🌌

<br/>

<a href="https://orbit-guard-tfyuemwqg6kmis98kvuphr.streamlit.app/">LAUNCH DEMO</a>
&nbsp; · &nbsp;
<a href="https://github.com/zaraaziz07/Orbit-Guard">SOURCE CODE</a>
&nbsp; · &nbsp;
<a href="#-mission-briefing">BACK TO TOP ↑</a>

</div>
