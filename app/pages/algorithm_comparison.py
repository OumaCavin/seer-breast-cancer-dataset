"""Algorithm Comparison page: benchmark four clustering families on 21 metrics."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from app.components import callout, metric_row, page_header
from app.data import load_metrics, load_rankings

# Metrics where a larger value indicates a better partition.
HIGHER_BETTER = [
    "Silhouette",
    "Dunn Index",
    "Connectivity",
    "Separation",
    "Compactness",
    "Purity",
    "NMI",
    "Homogeneity",
    "Completeness",
    "V-Measure",
    "Fowlkes-Mallows",
]

# Metrics where a smaller value indicates a better partition.
LOWER_BETTER = ["Davies-Bouldin", "Calinski-Harabasz", "Entropy"]

RADAR_METRICS = [
    "Silhouette",
    "Dunn Index",
    "Connectivity",
    "Purity",
    "NMI",
    "V-Measure",
]


def normalise(frame: pd.DataFrame, metric: str) -> pd.Series:
    """Scale a metric to the 0-1 range, respecting its direction."""
    values = frame[metric].astype(float)
    if metric in LOWER_BETTER:
        best = values.min()
        worst = values.max()
        if worst == best:
            return pd.Series(1.0, index=frame.index)
        return (worst - values) / (worst - best)
    best = values.max()
    worst = values.min()
    if best == worst:
        return pd.Series(1.0, index=frame.index)
    return (values - worst) / (best - worst)


def build() -> None:
    """Render the algorithm comparison page."""
    metrics = load_metrics()
    rankings = load_rankings()

    page_header(
        "Algorithm Comparison",
        "Twelve configurations across four clustering families, scored on "
        "internal validity, external validity and clinical separation.",
    )

    dbscan = metrics[metrics["Algorithm"].str.startswith("DBSCAN")]

    metric_row(
        [
            ("Configurations", str(len(metrics)), "Across 4 clustering families"),
            ("Metrics each", str(len(metrics.columns) - 1), "Internal, external and clinical"),
            ("Best silhouette", f"{metrics['Silhouette'].max():.3f}", dbscan.loc[dbscan["Silhouette"].idxmax(), "Algorithm"]),
            ("Lowest DB index", f"{metrics['Davies-Bouldin'].min():.4f}", dbscan.loc[dbscan["Davies-Bouldin"].idxmin(), "Algorithm"]),
            ("Lowest noise", f"{dbscan['Noise Ratio'].min() * 100:.2f}%", "Fraction retained by DBSCAN"),
        ]
    )

    st.divider()

    default_picks = [
        "DBSCAN (eps=0.1, ms=6)",
        "K-Means (K=15)",
        "GMM (n=15)",
        "Agglomerative (n=15)",
    ]
    default_picks = [name for name in default_picks if name in set(metrics["Algorithm"])]

    col_a, col_b = st.columns([1, 2])

    with col_a:
        st.subheader("Configurations")
        selected = st.multiselect(
            "Algorithms to plot",
            sorted(metrics["Algorithm"].unique()),
            default=default_picks,
            key="algo_selection",
        )
        if not selected:
            selected = default_picks
        chosen_metrics = st.multiselect(
            "Metrics on the radar",
            RADAR_METRICS,
            default=RADAR_METRICS,
            key="metric_selection",
        )
        if not chosen_metrics:
            chosen_metrics = RADAR_METRICS

    with col_b:
        st.subheader("Normalised validity profile")
        subset = metrics[metrics["Algorithm"].isin(selected)]
        rows = []
        for _, row in subset.iterrows():
            for metric in chosen_metrics:
                rows.append(
                    {
                        "Algorithm": row["Algorithm"],
                        "Metric": metric,
                        "Score": float(normalise(subset, metric).loc[row.name]),
                    }
                )
        radar = pd.DataFrame(rows)
        figure = px.line_polar(
            radar,
            r="Score",
            theta="Metric",
            color="Algorithm",
            line_close=True,
            range_r=[0, 1],
            labels={"Score": "Normalised score", "Metric": ""},
            height=520,
        )
        figure.update_layout(margin=dict(t=20, b=20), legend_title_text="")
        st.plotly_chart(figure, width="stretch")

    st.divider()

    col_c, col_d = st.columns(2)

    with col_c:
        st.subheader("External validity")
        external = subset[["Algorithm", "Adjusted Rand", "NMI", "Fowlkes-Mallows"]].copy()
        melted = external.melt(
            id_vars="Algorithm", var_name="Metric", value_name="Score"
        )
        figure = px.bar(
            melted,
            x="Score",
            y="Algorithm",
            orientation="h",
            color="Metric",
            barmode="group",
            labels={"Score": "Score", "Algorithm": "", "Metric": ""},
            height=380,
            color_discrete_sequence=["#0E7490", "#B45309", "#4F46E5"],
        )
        figure.update_layout(margin=dict(t=20, b=20), legend_title_text="")
        st.plotly_chart(figure, width="stretch")

    with col_d:
        st.subheader("Clinical separation")
        clinical = subset[["Algorithm", "Survival H-stat", "Survival Separation"]].copy()
        figure = px.bar(
            clinical.sort_values("Survival H-stat", ascending=False),
            x="Survival H-stat",
            y="Algorithm",
            orientation="h",
            color="Survival Separation",
            color_discrete_map={"Excellent": "#15803D", "Good": "#B45309", "Fair": "#C2410C"},
            labels={"Survival H-stat": "Kruskal-Wallis H statistic", "Algorithm": ""},
            height=380,
        )
        figure.update_layout(margin=dict(t=20, b=20), legend_title_text="")
        st.plotly_chart(figure, width="stretch")

    callout(
        "<strong>Reading the radar.</strong> Each spoke is scaled against the best "
        "and worst configuration in the current selection, so 1 means the "
        "strongest performer on that metric. DBSCAN dominates the internal "
        "validity spokes because it can model irregular cluster shapes and "
        "retain outlier cases; K-Means, GMM and Agglomerative clusterings "
        "compete on external validity but force every patient into a cluster, "
        "which removes the atypical cases a clinician would want flagged.",
        "info",
    )

    st.divider()

    st.subheader("Full metric table")
    display = metrics.copy()
    st.dataframe(display, hide_index=True, width="stretch")
    st.download_button(
        label="Download full metrics table",
        data=display.to_csv(index=False).encode("utf-8"),
        file_name="seer_algorithm_metrics.csv",
        mime="text/csv",
    )

    st.subheader("Average rank by configuration")
    st.dataframe(
        rankings[["Algorithm", "Average Rank"]].rename(
            columns={"Algorithm": "Configuration", "Average Rank": "Average rank"}
        ),
        hide_index=True,
        width="stretch",
    )
    st.caption(
        "Average rank aggregates the Silhouette, Calinski-Harabasz, Dunn Index, "
        "Purity, NMI and V-Measure rankings. A lower average rank is better. "
        "DBSCAN variants lead on internal validity while remaining competitive "
        "on every external metric, which is why the final model uses them."
    )


build()
