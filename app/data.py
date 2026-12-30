"""Cached data access layer.

Every loader is wrapped in st.cache_data so the CSV files are parsed once per
container instead of on every widget interaction. That is what keeps the app
responsive on a free-tier host with a tight memory ceiling.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from app.config import (
    CLUSTER_PROFILES_FILE,
    METRICS_FILE,
    OPTIMIZATION_FILE,
    PATIENT_DATA_FILE,
    RANKINGS_FILE,
    VARIABLE_DEFINITIONS_FILE,
)


@st.cache_data(show_spinner=False)
def load_patients() -> pd.DataFrame:
    """Return the patient-level cohort with assigned cluster labels."""
    frame = pd.read_csv(PATIENT_DATA_FILE)
    frame["Cluster"] = frame["Cluster"].astype(int)
    return frame


@st.cache_data(show_spinner=False)
def load_metrics() -> pd.DataFrame:
    """Return the algorithm comparison metrics table."""
    return pd.read_csv(METRICS_FILE)


@st.cache_data(show_spinner=False)
def load_rankings() -> pd.DataFrame:
    """Return per-metric algorithm rankings."""
    return pd.read_csv(RANKINGS_FILE)


@st.cache_data(show_spinner=False)
def load_optimization() -> pd.DataFrame:
    """Return the DBSCAN hyperparameter grid-search results."""
    return pd.read_csv(OPTIMIZATION_FILE)


@st.cache_data(show_spinner=False)
def load_cluster_profiles() -> pd.DataFrame:
    """Return the precomputed cluster profile summary."""
    return pd.read_csv(CLUSTER_PROFILES_FILE)


@st.cache_data(show_spinner=False)
def load_variable_definitions() -> pd.DataFrame:
    """Return clinical variable definitions and contextual notes."""
    return pd.read_csv(VARIABLE_DEFINITIONS_FILE)


@st.cache_data(show_spinner=False)
def cluster_profiles_from_patients(patients: pd.DataFrame) -> pd.DataFrame:
    """Recompute cluster profiles from the patient cohort.

    Used when a filter narrows the cohort, so profile statistics always match
    the rows currently on screen.
    """
    numeric = [
        "Age",
        "Tumor Size",
        "Regional Node Examined",
        "Reginol Node Positive",
        "Survival Months",
    ]
    grouped = patients.groupby("Cluster")[numeric].agg(["mean", "std", "count"])
    flat = grouped.copy()
    flat.columns = [f"{col}_{stat}" for col, stat in flat.columns]
    flat = flat.reset_index()
    flat["Size"] = flat["Age_count"].astype(int)
    flat["Percentage"] = (flat["Size"] / len(patients) * 100).round(1)
    return flat


def survival_rate(frame: pd.DataFrame, status_column: str = "Status") -> float:
    """Percentage of patients recorded as Alive."""
    if frame.empty:
        return float("nan")
    return float((frame[status_column] == "Alive").mean() * 100)


def noise_count(patients: pd.DataFrame) -> int:
    """Number of records DBSCAN labelled as noise (cluster id -1)."""
    return int((patients["Cluster"] == -1).sum())
