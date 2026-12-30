"""Methodology page: pipeline, parameters, variable glossary and deployment notes."""

from __future__ import annotations

import streamlit as st

from app.components import callout, page_header
from app.config import APP_REPOSITORY, APP_TITLE
from app.data import load_variable_definitions


def build() -> None:
    """Render the methodology page."""
    definitions = load_variable_definitions()

    page_header(
        "Methodology",
        "How the cohort was prepared, how the phenotypes were discovered, and how "
        "the deployed app reproduces every number in the interface.",
    )

    st.subheader("Analysis pipeline")
    stages = [
        (
            "01",
            "Cohort assembly",
            "The 2017 November SEER release is reduced to female breast cancer "
            "cases with complete staging, receptor and survival data. Missing "
            "values are imputed and the resulting cohort contains 4,024 "
            "patients across 16 clinical and demographic variables.",
        ),
        (
            "02",
            "Feature engineering",
            "Staging variables (grade, T stage, N stage, A stage) are ordinal "
            "encoded so clinical ordering is preserved, binary variables "
            "(vital status, hormone receptor status) are mapped to 0 and 1, "
            "and the remaining nominal categories are label encoded. Every "
            "numeric column of the encoded frame then enters the clustering "
            "space, which is 15 features in total.",
        ),
        (
            "03",
            "Hyperparameter search",
            "A grid over epsilon, min_samples and PCA projection strategy is "
            "scored with silhouette, Davies-Bouldin and Calinski-Harabasz. The "
            "winning configuration is eps = 0.1 with min_samples = 6.",
        ),
        (
            "04",
            "Comparative benchmarking",
            "K-Means, Gaussian Mixture Models and Agglomerative clustering are "
            "run at comparable cluster counts and scored on eighteen internal, "
            "external and clinical metrics.",
        ),
        (
            "05",
            "Clinical validation",
            "Survival separation across phenotypes is tested with a "
            "Kruskal-Wallis H statistic, and Kaplan-Meier curves estimate "
            "survival probability for each phenotype.",
        ),
        (
            "06",
            "Deployment",
            "The committed artefacts in output_v2/ are published with this app. "
            "The interface recomputes nothing at request time, which keeps the "
            "deployed instance within the free-tier memory ceiling and makes "
            "every displayed number traceable to a committed file.",
        ),
    ]
    for number, title, body in stages:
        st.markdown(f"**{number} - {title}**  \n{body}")

    st.divider()

    st.subheader("Model parameters")
    left, right = st.columns(2)
    with left:
        st.markdown(
            """
| Parameter | Value | Rationale |
|---|---|---|
| Algorithm | DBSCAN | Density-based; identifies irregular shapes and retains outliers |
| eps | 0.1 | Grid-search optimum; separates phenotypes without merging them |
| min_samples | 6 | Grid-search optimum; suppresses borderline density edges |
| Clusters recovered | 23 | Plus 19 records classified as noise |
| Noise fraction | 0.47% | Atypical cases retained rather than forced into a group |
| Feature space | 15 encoded features | Age, tumour size, nodes examined, nodes positive, follow-up time, vital status, grade, T/N/A stage, receptor status, race, marital status |
"""
        )
    with right:
        st.markdown(
            """
| Metric | Direction | Meaning |
|---|---|---|
| Silhouette | Higher is better | Separation of patients around their assigned cluster |
| Davies-Bouldin | Lower is better | Dispersion of clusters against their neighbours |
| Calinski-Harabasz | Higher is better | Ratio of between-cluster to within-cluster variance |
| Dunn Index | Higher is better | Smallest cluster distance against its largest diameter |
| Purity | Higher is better | Share of each cluster held by one class |
| NMI / V-Measure | Higher is better | Agreement with the clinical reference partition |
| Survival H-stat | Higher is better | Separation of follow-up time across phenotypes |
"""
        )

    st.divider()

    st.subheader("Variable glossary")
    glossary_columns = [
        "Variable",
        "Description",
        "Clinical Relevance",
        "Prognostic Impact",
    ]
    available = [column for column in glossary_columns if column in definitions.columns]
    st.dataframe(definitions[available], hide_index=True, width="stretch", height=420)

    st.divider()

    st.subheader("Interpretive limitation")
    callout(
        "<strong>Vital status and follow-up time are inside the clustering "
        "feature space.</strong> Because the encoded frame contributes both "
        "the binary vital status and the survival duration to the distance "
        "metric, DBSCAN partitions the cohort partly along the outcome itself. "
        "That is why every phenotype in this cohort is close to entirely alive "
        "or entirely deceased, and why the internal validity metrics reach "
        "near-perfect values such as a silhouette score of 1.00. The "
        "phenotypes therefore describe prognosis groups as much as they "
        "discover new structure, and they must not be read as independent "
        "predictors of survival. Re-running the clustering with the outcome "
        "variables excluded would be the appropriate way to test whether the "
        "same groups emerge from tumour characteristics alone.",
        "warn",
    )

    st.divider()

    st.subheader("Deployment and reproducibility")
    st.markdown(
        f"""
- **Application**: {APP_TITLE}, served by Streamlit Community Cloud.
- **Source of truth**: every chart and table is derived from the CSV and PNG
  artefacts committed under `output_v2/` in this repository.
- **Runtime**: Streamlit with cached data loading, so repeated interactions do
  not re-parse the cohort.
- **CI**: GitHub Actions runs linting, unit tests, headless app tests and a
  browser end-to-end pass on every push, and publishes fresh screenshots.
- **Repository**: {APP_REPOSITORY}
"""
    )

    callout(
        "<strong>Intended use.</strong> This project is academic coursework in "
        "public health data science. The phenotypes are statistical groupings of "
        "historical registry records, not diagnostic categories, and the "
        "threshold tables are descriptive rather than clinical guidance.",
        "warn",
    )


build()
