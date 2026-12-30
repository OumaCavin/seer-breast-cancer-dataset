<div align="center">

# SEER Breast Cancer Clustering Explorer

**Density-based phenotype discovery in 4,024 breast cancer patients**

[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org)
[![pandas](https://img.shields.io/badge/pandas-2.x-150458?logo=pandas&logoColor=white)](https://pandas.pydata.org)
[![NumPy](https://img.shields.io/badge/NumPy-1.26-013243?logo=numpy&logoColor=white)](https://numpy.org)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.4-F7931E?logo=scikit-learn&logoColor=white)](https://scikit-learn.org)
[![Plotly](https://img.shields.io/badge/Plotly-5.x-3F4F75?logo=plotly&logoColor=white)](https://plotly.com/python)
[![Jupyter](https://img.shields.io/badge/Jupyter-notebook-F37626?logo=jupyter&logoColor=white)](https://jupyter.org)
[![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)](https://hub.docker.com)
[![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-CI%20%2F%20CD-2088FF?logo=githubactions&logoColor=white)](https://github.com/features/actions)
[![Playwright](https://img.shields.io/badge/Playwright-end--to--end-2EBDD2?logo=playwright&logoColor=white)](https://playwright.dev)
[![pytest](https://img.shields.io/badge/pytest-0A9EDC?logo=pytest&logoColor=white)](https://pytest.org)
[![ruff](https://img.shields.io/badge/ruff-lint-D7FF64?logo=ruff&logoColor=white)](https://github.com/astral-sh/ruff)

[![Showcase site](https://img.shields.io/badge/Showcase-live-0E7490?style=flat-square)](https://nkel5rmn5wh3z.space.mcode.io)
[![Live application](https://img.shields.io/badge/Live%20application-Streamlit%20Cloud-FF4B4B?logo=streamlit&logoColor=white)](https://share.streamlit.io)
[![Source repository](https://img.shields.io/badge/Source-repository-OumaCavin%2Fseer--breast--cancer--dataset-181717?logo=github&logoColor=white)](https://github.com/OumaCavin/seer-breast-cancer-dataset)
[![Last commit](https://img.shields.io/github/last-commit/OumaCavin/seer-breast-cancer-dataset?style=flat-square)](https://github.com/OumaCavin/seer-breast-cancer-dataset/commits/main)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

</div>

---

An unsupervised learning study of the SEER breast cancer cohort, delivered as a
**live Streamlit application** with a six-page interactive interface, an
automated CI/CD pipeline and a reproducible artefact pipeline behind it.

The analysis partitions 4,024 patients into 23 patient phenotypes plus a
retained noise group, benchmarks four clustering families across eighteen
internal, external and clinical validity metrics, and validates the result
against patient survival.

| Cohort | Phenotypes | Noise | Median follow-up | Alive at last contact |
|---|---|---|---|---|
| 4,024 patients | 23 | 0.47% | 73 months | 84.7% |

---

## Deployments

Two deployment targets are supported and both follow the same `main` branch.

| # | Deployment | Target | Cost | Sleep behaviour | Link |
|---|---|---|---|---|---|
| 1 | **Showcase site** | Static hosting | Free | Always available | [nkel5rmn5wh3z.space.mcode.io](https://nkel5rmn5wh3z.space.mcode.io) |
| 2 | **Interactive application** | Streamlit Community Cloud | Free | Sleeps after 12 hours without traffic | [share.streamlit.io](https://share.streamlit.io) &middot; see [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) |
| 3 | **Source repository** | GitHub | Free | Always available | [OumaCavin/seer-breast-cancer-dataset](https://github.com/OumaCavin/seer-breast-cancer-dataset) |

The container deployment for Render is declared in `render.yaml` and built from
`Dockerfile`, and is documented in [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

The showcase site is a static companion that publishes the captured screens, the
rendered Mermaid diagrams and the cohort headline numbers, so the work can be
reviewed without starting the application.

---

## Application interface

Every screenshot below is captured from the running application by the
end-to-end pipeline and committed to `docs/screenshots/`.

| Overview | Data Explorer |
|---|---|
| ![Overview](docs/screenshots/overview.png) | ![Data Explorer](docs/screenshots/data_explorer.png) |

| Cluster Explorer | Algorithm Comparison |
|---|---|
| ![Cluster Explorer](docs/screenshots/cluster_explorer.png) | ![Algorithm Comparison](docs/screenshots/algorithm_comparison.png) |

| Clinical Insights | Methodology |
|---|---|
| ![Clinical Insights](docs/screenshots/clinical_insights.png) | ![Methodology](docs/screenshots/methodology.png) |

<details>
<summary>Mobile layout</summary>

![Mobile overview](docs/screenshots/overview_mobile.png)

</details>

---

## Technology

| Layer | Technology | Role |
|---|---|---|
| Interface | Streamlit 1.69 | Multi-page application shell, theming and widgets |
| Visualisation | Plotly | Interactive charts, radar comparison and Kaplan-Meier curves |
| Data | pandas, NumPy | Cohort handling and feature engineering |
| Modelling | scikit-learn | DBSCAN, K-Means, Gaussian Mixture Models and Agglomerative clustering |
| Statistics | SciPy | Kaplan-Meier estimator, Kruskal-Wallis and Dunn tests |
| Analysis | Jupyter | Reproducible analysis notebook |
| Quality | pytest, Streamlit AppTest | Headless page tests for every application page |
| End to end | Playwright | Browser run, navigation check and screenshot capture |
| Quality | ruff | Linting |
| Delivery | GitHub Actions | Lint, test, end-to-end and deploy verification |
| Hosting | Streamlit Community Cloud, Render | Free-tier deployment targets |

---

## Architecture

```mermaid
flowchart TB
    subgraph Registry["Source registry"]
        SEER["SEER Program release<br/>November 2017"]
    end

    subgraph Analysis["Analysis layer"]
        NB["SEER_DBSCAN_Clustering_Analysis.ipynb"]
        PIPE["dbscan_clustering_pipeline.py"]
        OPT["dbscan_optimized.py"]
        CMP["clustering_metrics_comparison.py"]
        VAR["variable_definitions.py"]
    end

    subgraph Artefacts["Committed artefacts"]
        COHORT["predictions/data_with_clusters.csv"]
        METRICS["metrics/comprehensive_metrics_comparison.csv"]
        RANKS["metrics/algorithm_rankings.csv"]
        GRID["metrics/optimization_results.csv"]
        PROFILES["cluster_profiles/cluster_profiles.csv"]
        FIGS["figures and plots"]
    end

    subgraph Application["Streamlit application"]
        ENTRY["streamlit_app.py"]
        DATA["app/data.py cached loaders"]
        SURV["app/survival.py Kaplan-Meier"]
        PAGES["app/pages six modules"]
        THEME["app/theme.py design system"]
    end

    subgraph Delivery["Delivery layer"]
        CI["GitHub Actions CI"]
        E2E["Playwright end-to-end run"]
        SHOTS["docs/screenshots"]
        CLOUD["Streamlit Community Cloud"]
        RENDER["Render container"]
    end

    SEER --> NB
    NB --> PIPE
    NB --> OPT
    NB --> CMP
    VAR --> NB
    PIPE --> COHORT
    PIPE --> METRICS
    CMP --> RANKS
    OPT --> GRID
    PIPE --> PROFILES
    PIPE --> FIGS

    COHORT --> DATA
    METRICS --> DATA
    RANKS --> DATA
    GRID --> DATA
    PROFILES --> DATA
    DATA --> PAGES
    SURV --> PAGES
    THEME --> PAGES
    ENTRY --> PAGES

    ENTRY --> CI
    CI --> E2E
    E2E --> SHOTS
    CI --> CLOUD
    CI --> RENDER
    CLOUD --> ENTRY
    RENDER --> ENTRY
```

The application reads the committed artefacts rather than re-running the
clustering at request time. That is what keeps the deployment inside the free
tier's memory ceiling and makes every displayed number traceable to a committed
file.

---

## Repository layout

```mermaid
flowchart TB
    ROOT["seer_breast_cancer_data/"]

    subgraph APP["Deployed application"]
        ENTRY["streamlit_app.py<br/>entry point"]
        MOD["app/<br/>config, data, survival, theme, components"]
        PAGES["app/pages/<br/>six page modules"]
        CFG[".streamlit/config.toml<br/>theme and server settings"]
    end

    subgraph ANALYSIS["Analysis layer"]
        NB["SEER_DBSCAN_Clustering_Analysis.ipynb<br/>main analysis notebook"]
        PIPE["dbscan_clustering_pipeline.py"]
        OPT["dbscan_optimized.py"]
        CMP["clustering_metrics_comparison.py"]
        VAR["variable_definitions.py"]
    end

    subgraph DATA["Data and committed artefacts"]
        CSV["SEER_Breast_Cancer_Dataset.csv<br/>source cohort"]
        OUT["output_v2/<br/>metrics, models, predictions, figures"]
    end

    subgraph DOCS["Documentation"]
        DR["docs/README.md<br/>project overview"]
        DEP["docs/DEPLOYMENT.md<br/>deployment guide"]
        DIAG["docs/diagrams/<br/>eight Mermaid diagrams"]
        SHOTS["docs/screenshots/<br/>seven application captures"]
        METH["docs/METHODOLOGY.md"]
        DD["docs/DATA_DICTIONARY.md"]
        HT["docs/HYPERPARAMETER_TUNING.md"]
        REF["docs/REFERENCES.md"]
    end

    subgraph OPS["Delivery and quality"]
        CI[".github/workflows/<br/>ci.yml and deploy.yml"]
        DOCK["Dockerfile and render.yaml"]
        TESTS["tests/<br/>pytest and AppTest suite"]
        SCRIPTS["scripts/<br/>screenshot capture, convention check"]
    end

    ROOT --> APP
    ROOT --> ANALYSIS
    ROOT --> DATA
    ROOT --> DOCS
    ROOT --> OPS
```

The complete diagram set lives in [`docs/diagrams/`](docs/diagrams) as raw
Mermaid files that GitHub renders directly:

| Diagram | Purpose |
|---|---|
| [`system-architecture.mmd`](docs/diagrams/system-architecture.mmd) | End-to-end system architecture |
| [`data-pipeline.mmd`](docs/diagrams/data-pipeline.mmd) | From source registry to validated phenotypes |
| [`clustering-algorithm.mmd`](docs/diagrams/clustering-algorithm.mmd) | DBSCAN workflow and parameter selection |
| [`metrics-evaluation.mmd`](docs/diagrams/metrics-evaluation.mmd) | The eighteen validity metrics and how they combine |
| [`data-model.mmd`](docs/diagrams/data-model.mmd) | Entity relationships across the dataset and artefacts |
| [`app-module-design.mmd`](docs/diagrams/app-module-design.mmd) | Streamlit module structure |
| [`ci-cd-pipeline.mmd`](docs/diagrams/ci-cd-pipeline.mmd) | Quality gate and delivery loop |
| [`deployment-topology.mmd`](docs/diagrams/deployment-topology.mmd) | Both deployment targets |

---

## Getting started

```bash
git clone https://github.com/OumaCavin/seer-breast-cancer-dataset.git
cd seer-breast-cancer-dataset

python -m pip install -r requirements.txt
streamlit run streamlit_app.py
```

The application is then served at `http://localhost:8501`.

To reproduce the analysis itself, install the full stack and open the
notebook:

```bash
python -m pip install -r requirements-notebook.txt
jupyter notebook SEER_DBSCAN_Clustering_Analysis.ipynb
```

`requirements.txt` holds the small runtime set that the deployment installs.
`requirements-notebook.txt` holds the complete analysis stack, including
Jupyter, statsmodels and lifelines.

---

## Quality pipeline

| Job | What it does |
|---|---|
| `conventions` | Verifies commit authorship, conventional commit subjects, the absence of platform branding and Chinese-language characters, and that no secret file is tracked |
| `lint` | Runs ruff over the application, scripts and tests |
| `test` | Runs the pytest suite, including a headless render of every application page through Streamlit's AppTest framework |
| `e2e` | Starts the real application, drives Chromium through every page, captures the screenshots and uploads them as an artefact |
| `deploy` | Confirms the live application answers with HTTP 200 and publishes refreshed screenshots back to the repository |

Run the same checks locally:

```bash
python scripts/check_repo_conventions.py
python -m pytest tests -v
python scripts/capture_screenshots.py --start-server
```

---

## Repository conventions

Every commit in this repository is authored and committed as
`OumaCavin <cavin.otieno012@gmail.com>` and follows the
`<type>(<scope>): <description>` subject format. No file contains platform
branding or non-English characters, and all content is attributed to
**Cavin Otieno**. `scripts/check_repo_conventions.py` enforces all of this in
CI.

---

## Methodological note

Vital status and follow-up time are part of the clustering feature space, so
DBSCAN partitions the cohort partly along the outcome itself. Every phenotype
in this cohort is consequently close to entirely alive or entirely deceased,
and the internal validity metrics reach near-perfect values. The phenotypes
describe prognosis groups as much as they discover new structure, and they
must not be read as independent predictors of survival. Re-running the
clustering with the outcome variables excluded would test whether the same
groups emerge from tumour characteristics alone.

---

## Data source and licence

The dataset was obtained from the November 2017 update of the SEER Program at
the National Cancer Institute. It is provided for research and educational
purposes; please cite the SEER Program when using it.

The analysis, code and documentation in this repository are authored by
**Cavin Otieno** as Master's coursework in Public Health Data Science.

---

## Documentation

| Document | Contents |
|---|---|
| [`docs/README.md`](docs/README.md) | Project overview and methodology summary |
| [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md) | Detailed methods |
| [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md) | Deployment guide for both targets |
| [`docs/DATA_DICTIONARY.md`](docs/DATA_DICTIONARY.md) | Variable definitions and clinical context |
| [`docs/HYPERPARAMETER_TUNING.md`](docs/HYPERPARAMETER_TUNING.md) | Tuning process |
| [`docs/REFERENCES.md`](docs/REFERENCES.md) | Academic citations |
| [`PRESENTATION_GUIDE.md`](PRESENTATION_GUIDE.md) | Walkthrough for presenting the work |