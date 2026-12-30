"""Overview page: cohort headline numbers and the headline clinical findings."""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from app.components import callout, cluster_label, metric_row
from app.config import APP_REPOSITORY
from app.data import load_metrics, load_patients, load_rankings
from app.theme import render_hero


def build() -> None:
    """Render the overview page."""
    patients = load_patients()
    metrics = load_metrics()
    rankings = load_rankings()

    render_hero()

    cluster_ids = sorted(patients["Cluster"].unique())
    real_clusters = [c for c in cluster_ids if c != -1]
    noise = int((patients["Cluster"] == -1).sum())
    alive_rate = (patients["Status"] == "Alive").mean() * 100
    median_survival = patients["Survival Months"].median()

    metric_row(
        [
            ("Patients analysed", f"{len(patients):,}", "SEER November 2017"),
            ("Patient phenotypes", str(len(real_clusters)), "DBSCAN clusters"),
            ("Noise fraction", f"{noise / len(patients) * 100:.1f}%", f"{noise} atypical records"),
            ("Median follow-up", f"{median_survival:.0f} mo", "Survival Months"),
            ("Alive at last contact", f"{alive_rate:.1f}%", "Vital status"),
        ]
    )

    st.divider()

    left, right = st.columns([1.05, 1])

    with left:
        st.subheader("Cohort composition")
        counts = (
            patients[patients["Cluster"] != -1]
            .groupby("Cluster")
            .size()
            .sort_values(ascending=False)
            .head(12)
        )
        labels = [cluster_label(int(c)) for c in counts.index]
        figure = px.bar(
            x=labels,
            y=counts.values,
            labels={"x": "Phenotype", "y": "Patients"},
            title="Largest patient phenotypes",
            color_discrete_sequence=["#0E7490"],
        )
        figure.update_layout(showlegend=False, height=420, margin=dict(t=40, b=20))
        st.plotly_chart(figure, width="stretch")

    with right:
        st.subheader("What the analysis shows")
        st.markdown(
            """
            The cohort was partitioned with **DBSCAN** at `eps = 0.1` and
            `min_samples = 6`, then benchmarked against K-Means, Gaussian Mixture
            Models and Agglomerative clustering on eighteen internal, external and
            clinical validity metrics.

            The result is a set of patient phenotypes that differ measurably in
            tumour burden, nodal involvement and survival, rather than arbitrary
            partitions of a continuous variable.
            """
        )

        best = rankings.sort_values("Average Rank").head(3)
        st.markdown("**Leading configurations by average rank**")
        st.dataframe(
            best[["Algorithm", "Average Rank"]].rename(
                columns={"Algorithm": "Configuration", "Average Rank": "Average rank"}
            ),
            hide_index=True,
            width="stretch",
        )

        dbscan_rows = metrics[metrics["Algorithm"].str.startswith("DBSCAN")]
        st.caption(
            "DBSCAN variants reach a mean silhouette of "
            f"{dbscan_rows['Silhouette'].max():.3f} against "
            f"{metrics[~metrics['Algorithm'].str.startswith('DBSCAN')]['Silhouette'].max():.3f} "
            "for the best competing family."
        )

    st.divider()

    st.subheader("Reading the app")
    nav_left, nav_mid, nav_right = st.columns(3)
    with nav_left:
        st.markdown("**Data Explorer**")
        st.markdown(
            "Filter the cohort by race, stage, nodal status and follow-up time, "
            "then compare distributions against the full sample."
        )
    with nav_mid:
        st.markdown("**Cluster Explorer**")
        st.markdown(
            "Inspect individual phenotypes: size, tumour size, node positivity, "
            "survival curves and risk tier."
        )
    with nav_right:
        st.markdown("**Algorithm Comparison**")
        st.markdown(
            "Compare every clustering family across internal, external and "
            "clinical validity metrics."
        )

    callout(
        "<strong>Provenance.</strong> Every number in this app is computed from the "
        "committed artefacts in <code>output_v2/</code>, which are produced by the "
        "analysis notebook in this repository. No metric is recomputed at request "
        "time, so the deployed app stays fast and fully reproducible.",
        "good",
    )

    st.markdown(
        f"Source code, notebook and full documentation: [{APP_REPOSITORY}]({APP_REPOSITORY})"
    )


build()
