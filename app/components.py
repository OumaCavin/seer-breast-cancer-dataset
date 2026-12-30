"""Reusable interface components shared across pages."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from app.config import CLUSTER_COLORS


def page_header(title: str, subtitle: str) -> None:
    """Render the standard page title block."""
    st.html(
        f"""
        <div class="page-head">
          <h2>{title}</h2>
          <p>{subtitle}</p>
        </div>
        """
    )


def callout(text: str, tone: str = "info") -> None:
    """Render an emphasised explanatory note.

    Parameters
    ----------
    text:
        Message body. May contain simple HTML markup.
    tone:
        One of "info", "warn" or "good".
    """
    css_class = {"info": "callout", "warn": "callout warn", "good": "callout good"}.get(
        tone, "callout"
    )
    st.html(f'<div class="{css_class}">{text}</div>')


def card(title: str, body: str) -> None:
    """Render a titled content card."""
    st.html(f'<div class="card"><div class="card-title">{title}</div>{body}</div>')


def pill(text: str, color: str) -> None:
    """Render an inline coloured label."""
    st.html(
        f'<span class="pill" style="background:{color}1A;color:{color};'
        f'border-color:{color}55">{text}</span>'
    )


def cluster_color(cluster_id: int) -> str:
    """Return a stable colour for a cluster identifier."""
    if cluster_id == -1:
        return "#64748B"
    return CLUSTER_COLORS[int(cluster_id) % len(CLUSTER_COLORS)]


def cluster_label(cluster_id: int) -> str:
    """Return a human readable label for a cluster identifier."""
    if cluster_id == -1:
        return "Noise"
    return f"Cluster {int(cluster_id)}"


def metric_row(items: list[tuple[str, str, str | None]]) -> None:
    """Render a row of metric cards.

    Parameters
    ----------
    items:
        Sequence of (label, value, help) tuples. The help text is optional and
        is attached to the card as a tooltip rather than shown as a change
        indicator, because the Streamlit delta arrow carries an up or down
        meaning that does not apply to descriptive cohort statistics.
    """
    columns = st.columns(len(items))
    for column, item in zip(columns, items, strict=False):
        label, value = item[0], item[1]
        help_text = item[2] if len(item) > 2 else None
        column.metric(label, value, help=help_text)


def dataframe_download(
    frame: pd.DataFrame,
    filename: str,
    label: str = "Download CSV",
    height: int = 420,
) -> None:
    """Render a dataframe with a download button above it."""
    st.download_button(
        label=label,
        data=frame.to_csv(index=False).encode("utf-8"),
        file_name=filename,
        mime="text/csv",
    )
    st.dataframe(frame, width="stretch", hide_index=True, height=height)


def empty_state(message: str) -> None:
    """Render a consistent empty-result message."""
    st.info(message)


def risk_tier(mean_survival: float, thresholds: tuple[float, float, float]) -> str:
    """Assign a risk tier to a cluster from its mean follow-up.

    The thresholds are the first, second and third quartiles of the cluster
    mean follow-up values, so the tiers always split the discovered
    phenotypes into four populated groups regardless of cohort composition.
    """
    q1, q2, q3 = thresholds
    if mean_survival >= q3:
        return "Favorable"
    if mean_survival >= q2:
        return "Intermediate"
    if mean_survival >= q1:
        return "Elevated"
    return "High"
