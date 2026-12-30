"""Shared configuration, paths and clinical constants for the SEER clustering app."""

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = REPO_ROOT / "output_v2"

PATIENT_DATA_FILE = OUTPUT_DIR / "predictions" / "data_with_clusters.csv"
METRICS_FILE = OUTPUT_DIR / "metrics" / "comprehensive_metrics_comparison.csv"
RANKINGS_FILE = OUTPUT_DIR / "metrics" / "algorithm_rankings.csv"
OPTIMIZATION_FILE = OUTPUT_DIR / "metrics" / "optimization_results.csv"
CLUSTER_PROFILES_FILE = OUTPUT_DIR / "cluster_profiles" / "cluster_profiles.csv"
VARIABLE_DEFINITIONS_FILE = OUTPUT_DIR / "reports" / "variable_definitions.csv"
FIGURES_DIR = OUTPUT_DIR / "figures"

APP_TITLE = "SEER Breast Cancer Clustering Explorer"
APP_TAGLINE = "Density-based phenotype discovery in 4,024 breast cancer patients"
APP_AUTHOR = "Cavin Otieno"
APP_REPOSITORY = "https://github.com/OumaCavin/seer-breast-cancer-dataset"

# Canonical display names. The source dataset ships with a typo in the
# "Regional Node Positive" header, so the raw column is mapped here once.
COL_AGE = "Age"
COL_RACE = "Race"
COL_MARITAL = "Marital Status"
COL_T_STAGE = "T Stage"
COL_N_STAGE = "N Stage"
COL_STAGE = "6th Stage"
COL_GRADE = "Grade"
COL_A_STAGE = "A Stage"
COL_TUMOR_SIZE = "Tumor Size"
COL_ESTROGEN = "Estrogen Status"
COL_PROGESTERONE = "Progesterone Status"
COL_NODES_EXAMINED = "Regional Node Examined"
COL_NODES_POSITIVE = "Reginol Node Positive"
COL_SURVIVAL = "Survival Months"
COL_STATUS = "Status"
COL_CLUSTER = "Cluster"

NOISE_LABEL = -1

# Short display names for the racial and ethnic categories. The registry
# stores a long combined label that does not fit on a chart axis.
RACE_SHORT = {
    "White": "White",
    "Black": "Black",
    "Other (American Indian/AK Native, Asian/Pacific Islander)": "American Indian / Asian / Pacific Islander",
}


def short_race(value: str) -> str:
    """Return a compact label for a racial and ethnic category."""
    return RACE_SHORT.get(str(value), str(value))

# Ordered stage labels, used for logical sorting rather than alphabetical order.
T_STAGE_ORDER = ["T1", "T2", "T3", "T4"]
N_STAGE_ORDER = ["N0", "N1", "N2", "N3"]

# Colour system shared by every chart so the pages read as one product.
PALETTE = [
    "#0E7490",
    "#B45309",
    "#4F46E5",
    "#BE123C",
    "#15803D",
    "#7C3AED",
    "#C2410C",
    "#0F766E",
    "#A21CAF",
    "#1D4ED8",
    "#65A30D",
    "#9F1239",
]

CLUSTER_COLORS = [
    "#0E7490",
    "#B45309",
    "#4F46E5",
    "#BE123C",
    "#15803D",
    "#7C3AED",
    "#C2410C",
    "#0F766E",
    "#A21CAF",
    "#1D4ED8",
    "#65A30D",
    "#9F1239",
    "#0369A1",
    "#A16207",
    "#5B21B6",
    "#9D174D",
    "#166534",
    "#9A3412",
    "#1E40AF",
    "#3F6212",
    "#86198F",
    "#7C2D12",
    "#334155",
    "#64748B",
]

RISK_TIERS = {
    "Favorable": "#15803D",
    "Intermediate": "#B45309",
    "Elevated": "#C2410C",
    "High": "#BE123C",
}
