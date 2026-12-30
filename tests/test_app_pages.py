"""Headless tests for every page of the Streamlit application.

Each page is exercised in isolation with Streamlit's AppTest framework, which
runs the real page code and exposes the rendered elements for assertions.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from streamlit.testing.v1 import AppTest  # noqa: E402

PAGES = [
    "overview",
    "data_explorer",
    "cluster_explorer",
    "algorithm_comparison",
    "clinical_insights",
    "methodology",
]

PAGE_PATHS = [REPO_ROOT / "app" / "pages" / f"{name}.py" for name in PAGES]


def run_page(path: Path) -> AppTest:
    """Run a single page module and return the finished app test object."""
    app = AppTest.from_file(str(path), default_timeout=180)
    app.run()
    return app


@pytest.mark.parametrize("page_path", PAGE_PATHS, ids=PAGES)
def test_page_renders_without_exception(page_path: Path) -> None:
    """Every page must render without raising an exception."""
    app = run_page(page_path)
    assert not app.exception, [str(item.value) for item in app.exception]


@pytest.mark.parametrize("page_path", PAGE_PATHS, ids=PAGES)
def test_page_reports_no_streamlit_errors(page_path: Path) -> None:
    """No page may surface a Streamlit error widget."""
    app = run_page(page_path)
    assert not app.error, [str(item.value) for item in app.exception]


@pytest.mark.parametrize("page_path", PAGE_PATHS, ids=PAGES)
def test_page_produces_output(page_path: Path) -> None:
    """Every page must produce visible output rather than an empty screen."""
    app = run_page(page_path)
    rendered = len(app.markdown) + len(app.subheader) + len(app.metric)
    assert rendered > 0, f"{page_path.name} produced no visible content"


def test_overview_reports_cohort_headline_numbers() -> None:
    """The overview headline metrics must match the committed cohort."""
    app = run_page(REPO_ROOT / "app" / "pages" / "overview.py")
    metrics = {item.label: item.value for item in app.metric}
    assert metrics["Patients analysed"] == "4,024"
    assert metrics["Patient phenotypes"] == "23"


def test_cluster_explorer_exposes_phenotype_metrics() -> None:
    """The cluster explorer must report metrics for the selected phenotypes."""
    app = run_page(REPO_ROOT / "app" / "pages" / "cluster_explorer.py")
    labels = [item.label for item in app.metric]
    assert "Patients in selection" in labels
    assert "Mean follow-up" in labels


def test_algorithm_comparison_lists_configurations() -> None:
    """The comparison page must offer the configuration picker."""
    app = run_page(REPO_ROOT / "app" / "pages" / "algorithm_comparison.py")
    assert len(app.multiselect) >= 1
    assert not app.exception


def test_entrypoint_navigation_builds() -> None:
    """The application entry point must boot and render the default page."""
    app = AppTest.from_file(str(REPO_ROOT / "streamlit_app.py"), default_timeout=180)
    app.run()
    assert not app.exception, [str(item.value) for item in app.exception]
    assert len(app.metric) > 0
