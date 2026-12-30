"""Clinical Insights page: survival stratification and health equity analysis."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from app.components import callout, metric_row, page_header
from app.config import N_STAGE_ORDER, T_STAGE_ORDER, short_race
from app.data import load_patients
from app.survival import describe_median_survival, kaplan_meier


def survival_curve(
    frame: pd.DataFrame, label_column: str, palette: list[str]
) -> pd.DataFrame:
    """Build a Kaplan-Meier table for a stratified cohort."""
    km = kaplan_meier(frame, label_column=label_column)
    return km


def build() -> None:
    """Render the clinical insights page."""
    patients = load_patients()

    page_header(
        "Clinical Insights",
        "How survival varies with stage, nodal burden, hormone receptor status "
        "and race, and what that means for the discovered phenotypes.",
    )

    overall = kaplan_meier(patients)
    km_median = describe_median_survival(overall)
    median = patients["Survival Months"].median()
    alive_rate = (patients["Status"] == "Alive").mean() * 100
    median_nodes = patients["Reginol Node Positive"].median()
    advanced = patients["6th Stage"].isin(["IIIB", "IIIC"]).mean() * 100

    metric_row(
        [
            (
                "Median follow-up",
                f"{median:.0f} mo",
                f"Kaplan-Meier median survival {km_median.lower()}",
            ),
            ("Alive at last contact", f"{alive_rate:.1f}%", f"{len(patients):,} patients"),
            ("Median positive nodes", f"{median_nodes:.0f}", "Every case is node-positive"),
            ("Stage IIIB or IIIC", f"{advanced:.1f}%", "Advanced local disease"),
            ("Phenotypes recovered", "23", "DBSCAN eps 0.1, min_samples 6"),
        ]
    )

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("Survival by tumour stage")
        km = survival_curve(patients, "T Stage", [])
        stage_order = [s for s in T_STAGE_ORDER if s in set(km["stratum"])]
        figure = px.line(
            km,
            x="time",
            y="survival",
            color="stratum",
            line_shape="hv",
            category_orders={"stratum": stage_order},
            labels={"time": "Months since diagnosis", "survival": "Survival probability", "stratum": "T stage"},
            color_discrete_sequence=["#15803D", "#B45309", "#C2410C", "#BE123C"],
            height=420,
        )
        figure.update_yaxes(range=[0, 1.02], tickformat=".0%")
        figure.update_layout(margin=dict(t=20, b=20), legend_title_text="")
        st.plotly_chart(figure, width="stretch")

    with right:
        st.subheader("Survival by nodal stage")
        km = survival_curve(patients, "N Stage", [])
        node_order = [s for s in N_STAGE_ORDER if s in set(km["stratum"])]
        figure = px.line(
            km,
            x="time",
            y="survival",
            color="stratum",
            line_shape="hv",
            category_orders={"stratum": node_order},
            labels={"time": "Months since diagnosis", "survival": "Survival probability", "stratum": "N stage"},
            color_discrete_sequence=["#0E7490", "#4F46E5", "#7C3AED", "#BE123C"],
            height=420,
        )
        figure.update_yaxes(range=[0, 1.02], tickformat=".0%")
        figure.update_layout(margin=dict(t=20, b=20), legend_title_text="")
        st.plotly_chart(figure, width="stretch")

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("Hormone receptor status")
        receptor = patients.copy()
        receptor["Receptor profile"] = [
            f"ER{estrogen[0]}/PR{progesterone[0]}"
            for estrogen, progesterone in zip(
                receptor["Estrogen Status"],
                receptor["Progesterone Status"],
                strict=True,
            )
        ]
        km = survival_curve(receptor, "Receptor profile", [])
        figure = px.line(
            km,
            x="time",
            y="survival",
            color="stratum",
            line_shape="hv",
            labels={"time": "Months since diagnosis", "survival": "Survival probability", "stratum": "Receptor profile"},
            color_discrete_sequence=["#0E7490", "#B45309", "#15803D", "#64748B"],
            height=420,
        )
        figure.update_yaxes(range=[0, 1.02], tickformat=".0%")
        figure.update_layout(margin=dict(t=20, b=20), legend_title_text="")
        st.plotly_chart(figure, width="stretch")

    with right:
        st.subheader("Nodal burden against survival")
        burden = patients.copy()
        burden["Positive node band"] = pd.cut(
            burden["Reginol Node Positive"],
            bins=[0, 1, 3, 6, 100],
            labels=["1 node", "2-3 nodes", "4-6 nodes", "7+ nodes"],
        )
        figure = px.box(
            burden,
            x="Positive node band",
            y="Survival Months",
            category_orders={
                "Positive node band": ["1 node", "2-3 nodes", "4-6 nodes", "7+ nodes"]
            },
            labels={"Positive node band": "Positive regional nodes", "Survival Months": "Follow-up (months)"},
            color_discrete_sequence=["#BE123C"],
        )
        figure.update_layout(showlegend=False, height=420, margin=dict(t=20, b=20))
        st.plotly_chart(figure, width="stretch")

    st.divider()

    st.subheader("Health equity across racial and ethnic groups")
    equity = (
        patients.groupby("Race")
        .agg(
            Patients=("Age", "size"),
            Median_follow_up=("Survival Months", "median"),
            Mean_positive_nodes=("Reginol Node Positive", "mean"),
            Mean_tumour_size=("Tumor Size", "mean"),
        )
        .reset_index()
        .sort_values("Median_follow_up", ascending=False)
    )
    equity["Race"] = equity["Race"].map(short_race)
    equity["Alive rate"] = (
        patients.assign(alive=patients["Status"] == "Alive")
        .groupby("Race")["alive"]
        .mean()
        .mul(100)
        .reindex(equity["Race"])
        .values
    )

    col_a, col_b = st.columns([1.35, 1])

    with col_a:
        figure = px.bar(
            equity,
            x="Race",
            y="Median_follow_up",
            color="Alive rate",
            color_continuous_scale=["#BE123C", "#B45309", "#15803D"],
            labels={
                "Race": "Race / ethnicity",
                "Median_follow_up": "Median follow-up (months)",
                "Alive rate": "Alive rate (%)",
            },
            height=420,
        )
        figure.update_layout(margin=dict(t=20, b=40), coloraxis_colorbar=dict(title="Alive %"))
        st.plotly_chart(figure, width="stretch")

    with col_b:
        st.dataframe(
            equity.rename(
                columns={
                    "Race": "Group",
                    "Patients": "Patients",
                    "Median_follow_up": "Median follow-up",
                    "Mean_positive_nodes": "Mean nodes",
                    "Mean_tumour_size": "Mean tumour",
                    "Alive rate": "Alive %",
                }
            ).round(1),
            hide_index=True,
            width="stretch",
        )

    callout(
        "<strong>Read the separation with care.</strong> Vital status and "
        "follow-up time are part of the clustering feature space, so a "
        "phenotype's survival profile is partly built into its definition. "
        "The comparisons below are therefore descriptive summaries of the "
        "discovered groups rather than independent prognostic evidence.",
        "warn",
    )

    callout(
        "<strong>Equity signal.</strong> Differences in follow-up and nodal burden "
        "between racial and ethnic groups in this cohort reflect documented "
        "structural disparities in screening access and treatment timing rather "
        "than biology. The clustering model deliberately does not include race as "
        "a clustering feature, so the phenotypes describe tumour behaviour "
        "rather than encoding the disparity; the tables above make the disparity "
        "visible instead of hiding it inside a cluster label.",
        "warn",
    )

    st.divider()

    st.subheader("Actionable thresholds")
    thresholds = (
        patients.assign(band=pd.cut(
            patients["Reginol Node Positive"],
            bins=[0, 1, 3, 6, 100],
            labels=["1 node", "2-3 nodes", "4-6 nodes", "7+ nodes"],
        ))
        .groupby("band", observed=True)
        .agg(
            Patients=("Age", "size"),
            Median_follow_up=("Survival Months", "median"),
            Alive_rate=("Status", lambda series: round((series == "Alive").mean() * 100, 1)),
        )
        .reset_index()
    )
    st.dataframe(thresholds, hide_index=True, width="stretch")
    st.caption(
        "Derived from the committed cohort artefacts. These descriptive "
        "thresholds support screening triage discussions; they are not clinical "
        "guidance and require validation against external cohorts before any "
        "care pathway depends on them."
    )


build()
