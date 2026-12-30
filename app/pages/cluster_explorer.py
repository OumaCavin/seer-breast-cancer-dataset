"""Cluster Explorer page: phenotype profiles, risk tiers and survival curves."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from app.components import (
    callout,
    cluster_color,
    cluster_label,
    metric_row,
    page_header,
    risk_tier,
)
from app.config import RISK_TIERS
from app.data import cluster_profiles_from_patients, load_patients
from app.survival import describe_median_survival, kaplan_meier


def build() -> None:
    """Render the cluster explorer page."""
    patients = load_patients()

    page_header(
        "Cluster Explorer",
        "Inspect the 23 patient phenotypes produced by DBSCAN: how large each "
        "group is, what distinguishes it, and how it survives.",
    )

    profiles = cluster_profiles_from_patients(patients)
    cohort_median = patients["Survival Months"].median()
    tier_thresholds = tuple(
        float(value)
        for value in profiles.loc[profiles["Cluster"] != -1, "Survival Months_mean"].quantile(
            [0.25, 0.5, 0.75]
        )
    )

    real_clusters = sorted([c for c in profiles["Cluster"].unique() if c != -1])

    # Default selection spans both mortality groups so the survival curves
    # show separation instead of a flat line.
    alive_pct = patients.assign(alive=patients["Status"] == "Alive").groupby("Cluster")[
        "alive"
    ].mean()
    ranked = profiles[profiles["Cluster"] != -1].sort_values("Size", ascending=False)
    survivors = [
        int(c) for c in ranked["Cluster"] if alive_pct.get(c, 0.0) > 0.99
    ][:2]
    non_survivors = [
        int(c) for c in ranked["Cluster"] if alive_pct.get(c, 1.0) < 0.01
    ][:2]
    default_selection = survivors + non_survivors or [
        int(c) for c in profiles[profiles["Cluster"] != -1].nlargest(4, "Size")["Cluster"]
    ]

    with st.sidebar:
        st.markdown("### Phenotype selection")
        selected = st.multiselect(
            "Clusters to highlight",
            real_clusters,
            default=default_selection,
            format_func=cluster_label,
            key="cluster_selection",
        )

    if not selected:
        selected = default_selection

    subset = patients[patients["Cluster"].isin(selected)]

    mean_survival = subset["Survival Months"].mean()
    alive_rate = (subset["Status"] == "Alive").mean() * 100
    mean_tumor = subset["Tumor Size"].mean()
    mean_positive_nodes = subset["Reginol Node Positive"].mean()

    metric_row(
        [
            ("Patients in selection", f"{len(subset):,}", f"{len(selected)} phenotypes"),
            ("Mean tumour size", f"{mean_tumor:.0f} mm", f"cohort mean {patients['Tumor Size'].mean():.0f} mm"),
            ("Mean positive nodes", f"{mean_positive_nodes:.1f}", f"cohort {patients['Reginol Node Positive'].mean():.1f}"),
            ("Mean follow-up", f"{mean_survival:.0f} mo", f"cohort median {cohort_median:.0f} mo"),
            ("Alive at last contact", f"{alive_rate:.1f}%", f"cohort {(patients['Status'] == 'Alive').mean() * 100:.1f}%"),
        ]
    )

    st.divider()

    left, right = st.columns([1.25, 1])

    with left:
        st.subheader("Tumour burden against follow-up")
        scatter = patients.copy()
        scatter["Phenotype"] = scatter["Cluster"].map(cluster_label)
        scatter["Highlight"] = [
            cluster_label(int(c)) if int(c) in selected else "Other phenotypes"
            for c in scatter["Cluster"]
        ]
        color_map = {cluster_label(int(c)): cluster_color(int(c)) for c in selected}
        color_map["Other phenotypes"] = "#D8DEE6"
        figure = px.scatter(
            scatter,
            x="Tumor Size",
            y="Survival Months",
            color="Highlight",
            color_discrete_map=color_map,
            opacity=0.5,
            labels={
                "Tumor Size": "Tumour size (mm)",
                "Survival Months": "Follow-up (months)",
                "Highlight": "",
            },
        )
        figure.update_layout(height=480, margin=dict(t=20, b=20), legend_title_text="")
        figure.update_traces(marker={"size": 5})
        st.plotly_chart(figure, width="stretch")

    with right:
        st.subheader("Survival by phenotype")
        bars = profiles[profiles["Cluster"] != -1].copy()
        bars["Phenotype"] = bars["Cluster"].map(cluster_label)
        bars["Tier"] = bars["Survival Months_mean"].apply(
            lambda value: risk_tier(value, tier_thresholds)
        )
        bars = bars.sort_values("Survival Months_mean", ascending=False)
        figure = px.bar(
            bars,
            x="Survival Months_mean",
            y="Phenotype",
            orientation="h",
            color="Tier",
            color_discrete_map=RISK_TIERS,
            labels={
                "Survival Months_mean": "Mean follow-up (months)",
                "Phenotype": "",
                "Tier": "Risk tier",
            },
            height=480,
        )
        figure.update_layout(margin=dict(t=20, b=20), legend_title_text="")
        st.plotly_chart(figure, width="stretch")

    st.divider()

    st.subheader("Kaplan-Meier survival for the selected phenotypes")
    km = kaplan_meier(subset, label_column="Cluster")
    km["Phenotype"] = km["stratum"].map(lambda value: cluster_label(int(value)))
    reference = kaplan_meier(patients)
    reference["Phenotype"] = "All patients"
    km = pd.concat([km, reference], ignore_index=True)
    figure = px.line(
        km,
        x="time",
        y="survival",
        color="Phenotype",
        line_dash="Phenotype",
        line_shape="hv",
        labels={"time": "Months since diagnosis", "survival": "Survival probability", "Phenotype": "Phenotype"},
        color_discrete_map={
            **{cluster_label(int(c)): cluster_color(int(c)) for c in selected},
            "All patients": "#64748B",
        },
        line_dash_map={"All patients": "dash"},
        height=440,
    )
    figure.update_yaxes(range=[0, 1.02], tickformat=".0%")
    figure.update_layout(margin=dict(t=20, b=20), legend_title_text="")
    st.plotly_chart(figure, width="stretch")

    overall = kaplan_meier(patients)
    overall_median = describe_median_survival(overall)
    callout(
        f"<strong>Median survival in the full cohort is {overall_median}.</strong> "
        "The step curves above show the probability of surviving beyond each "
        "follow-up time. Curves that separate early and stay apart indicate a "
        "phenotype whose prognosis differs systematically from the rest of the "
        "cohort, rather than a difference that closes over time.",
        "info",
    )

    st.divider()

    st.subheader("Phenotype profile")
    table = bars[
        [
            "Phenotype",
            "Size",
            "Percentage",
            "Age_mean",
            "Tumor Size_mean",
            "Reginol Node Positive_mean",
            "Survival Months_mean",
            "Tier",
        ]
    ].rename(
        columns={
            "Age_mean": "Mean age",
            "Tumor Size_mean": "Mean tumour (mm)",
            "Reginol Node Positive_mean": "Mean positive nodes",
            "Survival Months_mean": "Mean follow-up (months)",
            "Percentage": "Share of cohort",
        }
    )
    st.dataframe(table.round(1), hide_index=True, width="stretch", height=880)
    st.download_button(
        label="Download phenotype profiles",
        data=table.to_csv(index=False).encode("utf-8"),
        file_name="seer_phenotype_profiles.csv",
        mime="text/csv",
    )

    st.caption(
        "Risk tiers split the phenotypes on the quartiles of their mean "
        f"follow-up (cuts at {tier_thresholds[0]:.0f}, {tier_thresholds[1]:.0f} "
        f"and {tier_thresholds[2]:.0f} months). Mean follow-up is not a "
        "survival estimate and should be read alongside the Kaplan-Meier curves "
        "above, which account for censoring."
    )


build()
