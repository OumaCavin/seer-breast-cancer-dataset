"""A dependency-free Kaplan-Meier estimator.

The estimator is implemented locally so the deployed app does not need a
compiled survival-analysis package, which keeps the Community Cloud build
fast and the free-tier memory footprint small.
"""

from __future__ import annotations

import pandas as pd


def kaplan_meier(
    frame: pd.DataFrame,
    time_column: str = "Survival Months",
    status_column: str = "Status",
    label_column: str | None = None,
) -> pd.DataFrame:
    """Estimate survival probability with the Kaplan-Meier product-limit method.

    Parameters
    ----------
    frame:
        Rows to analyse.
    time_column:
        Follow-up time in months.
    status_column:
        Column holding the vital status. The literal value "Alive" is treated
        as censored and anything else as an observed event.
    label_column:
        Optional column used to stratify the cohort into separate curves.

    Returns
    -------
    pandas.DataFrame
        Columns time, survival, at_risk, events and stratum. The survival
        value is the probability of surviving beyond time.
    """
    if frame.empty:
        return pd.DataFrame(
            columns=["time", "survival", "at_risk", "events", "stratum"]
        )

    working = frame.copy()
    working["_event"] = (working[status_column] != "Alive").astype(int)
    working["_time"] = pd.to_numeric(working[time_column], errors="coerce")
    working = working.dropna(subset=["_time"])
    if label_column is not None:
        working["_stratum"] = working[label_column].astype(str)
    else:
        working["_stratum"] = "All patients"

    records: list[dict] = []
    for stratum, group in working.groupby("_stratum", sort=True):
        group = group.sort_values("_time")
        times = sorted(group["_time"].unique())
        survival = 1.0
        for moment in times:
            at_risk = int((group["_time"] >= moment).sum())
            events = int(((group["_time"] == moment) & (group["_event"] == 1)).sum())
            if at_risk > 0 and events > 0:
                survival *= 1 - (events / at_risk)
            records.append(
                {
                    "time": float(moment),
                    "survival": float(survival),
                    "at_risk": at_risk,
                    "events": events,
                    "stratum": stratum,
                }
            )

    return pd.DataFrame.from_records(records)


def median_survival(km: pd.DataFrame) -> float:
    """First time point where the survival estimate drops to 0.5 or below."""
    if km.empty:
        return float("nan")
    below = km[km["survival"] <= 0.5]
    if below.empty:
        return float("nan")
    return float(below["time"].iloc[0])


def describe_median_survival(km: pd.DataFrame) -> str:
    """Return a display string for the Kaplan-Meier median survival.

    The median is not reached when the survival estimate never drops to 0.5,
    which is itself a meaningful result rather than a missing value.
    """
    value = median_survival(km)
    if pd.isna(value):
        return "Not reached"
    return f"{value:.0f} months"
