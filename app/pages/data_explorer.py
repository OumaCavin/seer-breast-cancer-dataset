"""Data Explorer page: interactive cohort filtering and distribution analysis."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from app.components import callout, cluster_label, dataframe_download, metric_row, page_header
from app.config import N_STAGE_ORDER, T_STAGE_ORDER
from app.data import load_patients

AGE_MIN = 20
AGE_MAX = 100


def apply_filters(
    patients: pd.DataFrame,
    races: list[str],
    t_stages: list[str],
    n_stages: list[str],
    status: str,
    age_range: tuple[int, int],
    clusters: list[int],
) -> pd.DataFrame:
    """Filter the patient cohort using the sidebar controls."""
    frame = patients
    if races:
        frame = frame[frame["Race"].isin(races)]
    if t_stages:
        frame = frame[frame["T Stage"].isin(t_stages)]
    if n_stages:
        frame = frame[frame["N Stage"].isin(n_stages)]
    if status != "All":
        frame = frame[frame["Status"] == status]
    frame = frame[
        (frame["Age"] >= age_range[0]) & (frame["Age"] <= age_range[1])
    ]
    if clusters:
        frame = frame[frame["Cluster"].isin(clusters)]
    return frame


def build() -> None:
    """Render the data explorer page."""
    patients = load_patients()

    page_header(
        "Data Explorer",
        "Filter the 4,024-patient SEER cohort and inspect how the filtered subset "
        "differs from the full sample.",
    )

    races = sorted(patients["Race"].unique())
    t_stages = [s for s in T_STAGE_ORDER if s in set(patients["T Stage"])]
    n_stages = [s for s in N_STAGE_ORDER if s in set(patients["N Stage"])]
    all_clusters = sorted(patients["Cluster"].unique())

    with st.sidebar:
        st.markdown("### Cohort filters")
        with st.form("cohort_filters"):
            selected_races = st.multiselect(
                "Race / ethnicity", races, default=[], key="filter_races"
            )
            selected_t = st.multiselect(
                "Tumour stage (T)", t_stages, default=[], key="filter_t"
            )
            selected_n = st.multiselect(
                "Nodal stage (N)", n_stages, default=[], key="filter_n"
            )
            status = st.radio(
                "Vital status",
                ["All", "Alive", "Dead"],
                horizontal=True,
                key="filter_status",
            )
            age_range = st.slider(
                "Age at diagnosis",
                min_value=AGE_MIN,
                max_value=AGE_MAX,
                value=(AGE_MIN, AGE_MAX),
                step=1,
                key="filter_age",
            )
            selected_clusters = st.multiselect(
                "Phenotype",
                all_clusters,
                default=[],
                format_func=cluster_label,
                key="filter_clusters",
            )
            submitted = st.form_submit_button("Apply filters", type="primary")

    if submitted:
        st.session_state["filtered_cohort"] = apply_filters(
            patients,
            selected_races,
            selected_t,
            selected_n,
            status,
            age_range,
            selected_clusters,
        )
        st.session_state["filters_applied"] = True

    cohort = st.session_state.get("filtered_cohort", patients)

    if cohort.empty:
        callout(
            "<strong>No patients match the current filter combination.</strong> "
            "Relax one or more constraints in the sidebar and apply again.",
            "warn",
        )
        return

    active = st.session_state.get("filters_applied", False)
    coverage = len(cohort) / len(patients) * 100
    alive_rate = (cohort["Status"] == "Alive").mean() * 100
    baseline_alive = (patients["Status"] == "Alive").mean() * 100

    metric_row(
        [
            ("Patients in view", f"{len(cohort):,}", f"{coverage:.1f}% of cohort"),
            ("Median age", f"{cohort['Age'].median():.0f}", f"cohort {patients['Age'].median():.0f}"),
            ("Median tumour size", f"{cohort['Tumor Size'].median():.0f} mm", f"cohort median {patients['Tumor Size'].median():.0f} mm"),
            ("Alive at last contact", f"{alive_rate:.1f}%", f"cohort {baseline_alive:.1f}%"),
            ("Phenotypes present", str(cohort["Cluster"].nunique()), "including noise"),
        ]
    )

    if not active:
        callout(
            "<strong>Showing the full cohort.</strong> Use the controls in the "
            "sidebar to narrow the population; the filter panel is submitted as a "
            "single action so the charts redraw once rather than on every keystroke.",
            "info",
        )

    st.divider()

    col_a, col_b, col_c = st.columns(3)

    with col_a:
        st.subheader("Age distribution")
        figure = px.histogram(
            cohort,
            x="Age",
            nbins=30,
            marginal="box",
            labels={"Age": "Age at diagnosis (years)", "count": "Patients"},
            color_discrete_sequence=["#0E7490"],
        )
        figure.update_layout(showlegend=False, height=360, margin=dict(t=30, b=20))
        st.plotly_chart(figure, width="stretch")

    with col_b:
        st.subheader("Tumour size")
        figure = px.histogram(
            cohort,
            x="Tumor Size",
            nbins=30,
            marginal="box",
            labels={"Tumor Size": "Tumour size (mm)", "count": "Patients"},
            color_discrete_sequence=["#B45309"],
        )
        figure.update_layout(showlegend=False, height=360, margin=dict(t=30, b=20))
        st.plotly_chart(figure, width="stretch")

    with col_c:
        st.subheader("Follow-up time")
        figure = px.histogram(
            cohort,
            x="Survival Months",
            nbins=30,
            marginal="box",
            labels={"Survival Months": "Follow-up (months)", "count": "Patients"},
            color_discrete_sequence=["#4F46E5"],
        )
        figure.update_layout(showlegend=False, height=360, margin=dict(t=30, b=20))
        st.plotly_chart(figure, width="stretch")

    st.divider()

    col_d, col_e = st.columns(2)

    with col_d:
        st.subheader("Stage distribution")
        t_counts = cohort.groupby("T Stage").size().reindex(t_stages).fillna(0).astype(int)
        n_counts = cohort.groupby("N Stage").size().reindex(n_stages).fillna(0).astype(int)
        figure = px.bar(
            x=t_stages + n_stages,
            y=list(t_counts.values) + list(n_counts.values),
            labels={"x": "Stage", "y": "Patients"},
            title="Tumour stage and nodal stage counts",
            color_discrete_sequence=["#0E7490"],
        )
        figure.update_layout(showlegend=False, height=380, margin=dict(t=40, b=20))
        st.plotly_chart(figure, width="stretch")

    with col_e:
        st.subheader("Nodal involvement")
        figure = px.box(
            cohort,
            x="N Stage",
            y="Reginol Node Positive",
            category_orders={"N Stage": n_stages},
            labels={
                "N Stage": "Nodal stage",
                "Reginol Node Positive": "Positive regional nodes",
            },
            color_discrete_sequence=["#BE123C"],
        )
        figure.update_layout(showlegend=False, height=380, margin=dict(t=30, b=20))
        st.plotly_chart(figure, width="stretch")

    st.divider()

    st.subheader("Cohort records")
    display_columns = [
        "Age",
        "Race",
        "T Stage",
        "N Stage",
        "6th Stage",
        "Grade",
        "Tumor Size",
        "Estrogen Status",
        "Progesterone Status",
        "Regional Node Examined",
        "Reginol Node Positive",
        "Survival Months",
        "Status",
        "Cluster",
    ]
    renamed = cohort[display_columns].rename(
        columns={"Reginol Node Positive": "Regional Node Positive"}
    )
    dataframe_download(renamed, "seer_filtered_cohort.csv", "Download filtered cohort")

    callout(
        "<strong>Reading the boxes.</strong> The median line inside each box is "
        "the median number of positive regional nodes for that nodal stage. A "
        "rising median across N0 to N3 confirms that the staging variables carry "
        "the expected ordinal signal in this cohort.",
        "info",
    )


build()
