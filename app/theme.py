"""Visual identity for the app: custom CSS, colour helpers and branding."""

from __future__ import annotations

import streamlit as st

from app.config import APP_AUTHOR, APP_REPOSITORY, APP_TAGLINE, APP_TITLE

APP_CSS = """
<style>
  .block-container {
    padding-top: 3.1rem;
    padding-bottom: 3rem;
    max-width: 1400px;
  }

  .hero {
    position: relative;
    border-radius: 18px;
    padding: 2.1rem 2.3rem 1.9rem 2.3rem;
    margin-bottom: 1.5rem;
    background: linear-gradient(118deg, #0E7490 0%, #155E75 42%, #1E3A8A 100%);
    color: #F8FAFC;
    box-shadow: 0 14px 34px -18px rgba(15, 23, 42, 0.65);
    overflow: hidden;
  }
  .hero::after {
    content: "";
    position: absolute;
    right: -70px;
    top: -70px;
    width: 260px;
    height: 260px;
    border-radius: 50%;
    background: rgba(248, 250, 252, 0.09);
  }
  .hero-eyebrow {
    font-size: 0.74rem;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: #BAE6F3;
    font-weight: 700;
    margin-bottom: 0.55rem;
  }
  .hero-title {
    font-size: 2.05rem;
    font-weight: 750;
    line-height: 1.15;
    margin: 0 0 0.5rem 0;
  }
  .hero-subtitle {
    font-size: 1.02rem;
    color: #E0F2FE;
    margin: 0 0 1.1rem 0;
    max-width: 60ch;
  }
  .hero-meta {
    font-size: 0.83rem;
    color: #CFFAFE;
    display: flex;
    flex-wrap: wrap;
    gap: 0.45rem 1.35rem;
  }
  .hero-meta span { white-space: nowrap; }

  .page-head {
    border-left: 5px solid #0E7490;
    padding: 0.15rem 0 0.15rem 0.95rem;
    margin-bottom: 1.35rem;
  }
  .page-head h2 {
    margin: 0 0 0.3rem 0;
    font-size: 1.6rem;
    font-weight: 720;
    color: #0F172A;
    line-height: 1.2;
  }
  .page-head p {
    margin: 0;
    color: #475569;
    font-size: 0.97rem;
  }

  .card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 14px;
    padding: 1.05rem 1.2rem;
    margin-bottom: 0.85rem;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.05);
  }
  .card-title {
    font-size: 0.79rem;
    letter-spacing: 0.11em;
    text-transform: uppercase;
    color: #0E7490;
    font-weight: 700;
    margin-bottom: 0.45rem;
  }

  .callout {
    border-radius: 12px;
    padding: 0.9rem 1.05rem;
    margin: 0.35rem 0 0.9rem 0;
    border-left: 4px solid #0E7490;
    background: #F0F9FF;
    color: #0F172A;
    font-size: 0.94rem;
    line-height: 1.55;
  }
  .callout strong { color: #0E7490; }
  .callout.warn { border-left-color: #B45309; background: #FFFBEB; }
  .callout.warn strong { color: #B45309; }
  .callout.good { border-left-color: #15803D; background: #F0FDF4; }
  .callout.good strong { color: #15803D; }

  .pill {
    display: inline-block;
    border-radius: 999px;
    padding: 0.2rem 0.72rem;
    font-size: 0.78rem;
    font-weight: 600;
    margin: 0 0.35rem 0.35rem 0;
    border: 1px solid transparent;
  }

  .app-footer {
    border-top: 1px solid #E2E8F0;
    margin-top: 2.6rem;
    padding-top: 1.05rem;
    font-size: 0.82rem;
    color: #64748B;
  }
  .app-footer a { color: #0E7490; text-decoration: none; }
  .app-footer a:hover { text-decoration: underline; }

  [data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 14px;
    padding: 0.85rem 1rem 0.95rem 1rem;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.05);
  }
  [data-testid="stMetricLabel"] { color: #64748B; font-weight: 600; }
  [data-testid="stMetricValue"] { color: #0F172A; }

  [data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden; }
</style>
"""


def inject_css() -> None:
    """Inject the stylesheet that defines the visual identity."""
    st.html(APP_CSS)


def render_hero() -> None:
    """Render the branded hero banner at the top of the first page."""
    st.html(
        f"""
        <div class="hero">
          <div class="hero-eyebrow">Surveillance, Epidemiology and End Results Program</div>
          <div class="hero-title">{APP_TITLE}</div>
          <div class="hero-subtitle">{APP_TAGLINE}</div>
          <div class="hero-meta">
            <span>Author: {APP_AUTHOR}</span>
            <span>Algorithm: DBSCAN (eps 0.1, min_samples 6)</span>
            <span>Licence: research and educational use</span>
          </div>
        </div>
        """
    )


def render_footer() -> None:
    """Render the shared page footer."""
    st.html(
        f"""
        <div class="app-footer">
          <strong>{APP_TITLE}</strong> &middot; Analysis by {APP_AUTHOR} &middot;
          <a href="{APP_REPOSITORY}" target="_blank" rel="noopener">Source repository</a> &middot;
          Built with Streamlit, scikit-learn and Plotly.
        </div>
        """
    )
