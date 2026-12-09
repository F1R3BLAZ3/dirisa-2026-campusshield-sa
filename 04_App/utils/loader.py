"""Cached, hot-swappable data and model loaders for CampusShield SA."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
import shap
import streamlit as st

MAIN_CHALLENGE_DIR = Path(__file__).resolve().parents[2]
PROCESSED_DIR = MAIN_CHALLENGE_DIR / "01_Data" / "02_Processed"
MODELS_ROOT = MAIN_CHALLENGE_DIR / "03_Models"
_models_subdir = os.environ.get("CAMPUSSHIELD_MODELS_SUBDIR", "").strip()
MODELS_DIR = (MODELS_ROOT / _models_subdir) if (_models_subdir and (MODELS_ROOT / _models_subdir).exists()) else MODELS_ROOT

PROVINCE_COORDS: dict[str, tuple[float, float]] = {
    "Gauteng": (-26.2041, 28.0473),
    "Western Cape": (-33.9249, 18.4241),
    "KwaZulu-Natal": (-29.8587, 31.0218),
    "Eastern Cape": (-32.9833, 27.8667),
    "Free State": (-29.1167, 26.2167),
    "Limpopo": (-23.9045, 29.4689),
    "North West": (-25.8652, 25.6442),
    "Mpumalanga": (-25.4753, 30.9694),
    "Northern Cape": (-28.7282, 24.7499),
}

# Coordinates and province mapping for all 51 standardised institutions in dhet_and_reference_clean.csv
INSTITUTION_GEO_LOOKUP: dict[str, tuple[str, float, float]] = {
    # Public Universities (20)
    "CPUT": ("Western Cape", -33.9324, 18.6400),
    "UCT": ("Western Cape", -33.9577, 18.4612),
    "UWC": ("Western Cape", -33.9335, 18.6285),
    "SU": ("Western Cape", -33.9328, 18.8644),
    "CUT": ("Free State", -29.1213, 26.2156),
    "UFS": ("Free State", -29.1076, 26.1925),
    "UKZN": ("KwaZulu-Natal", -29.8673, 30.9807),
    "MUT": ("KwaZulu-Natal", -29.9696, 30.9135),
    "UNIZULU": ("KwaZulu-Natal", -28.8535, 31.8510),
    "NMMU": ("Eastern Cape", -34.0005, 25.6695),
    "RU": ("Eastern Cape", -33.3132, 26.5197),
    "UFH": ("Eastern Cape", -32.7859, 26.8490),
    "WSU": ("Eastern Cape", -31.5917, 28.7498),
    "NWU": ("North West", -26.6889, 27.0927),
    "SMU": ("Gauteng", -25.6186, 28.0170),
    "TUT": ("Gauteng", -25.7313, 28.1618),
    "UJ": ("Gauteng", -26.1825, 28.0002),
    "WITS": ("Gauteng", -26.1929, 28.0305),
    "UL": ("Limpopo", -23.8888, 29.7385),
    "UV": ("Limpopo", -22.9762, 30.4465),
    # TVET Colleges (31)
    "TVET-BUFFALO-CITY": ("Eastern Cape", -32.9896, 27.9024),
    "TVET-IKHALA": ("Eastern Cape", -31.5478, 27.5435),
    "TVET-INGWE": ("Eastern Cape", -30.9039, 28.9830),
    "TVET-KING-HINTSA": ("Eastern Cape", -32.3316, 28.1497),
    "TVET-LOVEDALE": ("Eastern Cape", -32.8780, 27.3921),
    "TVET-PE": ("Eastern Cape", -33.9660, 25.6111),
    "TVET-CAPETOWN": ("Western Cape", -33.9281, 18.4232),
    "TVET-FALSE-BAY": ("Western Cape", -34.1294, 18.4480),
    "TVET-NORTHLINK": ("Western Cape", -33.8901, 18.5800),
    "TVET-WEST-COAST": ("Western Cape", -33.4608, 18.7190),
    "TVET-CAPRICORN": ("Limpopo", -23.9016, 29.4555),
    "TVET-LEPHALALE": ("Limpopo", -23.6665, 27.7448),
    "TVET-LETABA": ("Limpopo", -23.8315, 30.1635),
    "TVET-MOPANI": ("Limpopo", -23.9445, 31.1411),
    "TVET-SEKHUKHUNE": ("Limpopo", -25.0956, 29.4193),
    "TVET-VHEMBE": ("Limpopo", -22.9500, 30.4833),
    "TVET-WATERBERG": ("Limpopo", -24.1852, 29.0056),
    "TVET-CJC": ("Gauteng", -26.2044, 28.0456),
    "TVET-TSHWANE-SOUTH": ("Gauteng", -25.7549, 28.1653),
    "TVET-COASTAL": ("KwaZulu-Natal", -29.9619, 30.9182),
    "TVET-ELANGENI": ("KwaZulu-Natal", -29.8118, 30.8588),
    "TVET-ESAYIDI": ("KwaZulu-Natal", -30.7411, 30.4549),
    "TVET-MNAMBITHI": ("KwaZulu-Natal", -28.5597, 29.7808),
    "TVET-MTHASHANA": ("KwaZulu-Natal", -27.7695, 30.7917),
    "TVET-UMFOLOZI": ("KwaZulu-Natal", -28.7780, 32.0378),
    "TVET-UMNGUNGUNDLOVU": ("KwaZulu-Natal", -29.6006, 30.3794),
    "TVET-EHLANZENI": ("Mpumalanga", -25.4753, 30.9694),
    "TVET-GOLDFIELDS": ("Free State", -27.9774, 26.7351),
    "TVET-ORBIT": ("North West", -25.6676, 27.2421),
    "TVET-TALETSO": ("North West", -25.8652, 25.6442),
    "TVET-VUSELELA": ("North West", -26.8634, 26.6667),
}

# Categorical locality classifications per SCAD_33_Codebook.pdf (p. 6) — NEVER counts
LOCNUM_CATEGORIES: dict[int, str] = {
    1: "1 — Capital city",
    2: "2 — Other major urban area (>100 000)",
    3: "3 — Rural / smaller town (<100 000)",
    4: "4 — Multiple urban areas",
    5: "5 — Multiple rural areas",
    6: "6 — Province / region listed only",
    7: "7 — Nationwide multi-site campaign",
}


def _require_path(path: Path, context: str = "required data/model artefact") -> Path:
    """Stop cleanly in Streamlit UI if a deployment artefact is missing."""
    if not path.exists():
        st.error(
            f"Missing {context}: `{path.name}` (expected under `{path.parent.name}/`). "
            "Ensure all processed data and model artefacts are synced for deployment."
        )
        st.stop()
    return path


def _mtime(path: Path) -> float:
    return _require_path(path).stat().st_mtime


@st.cache_data(show_spinner=False)
def _read_csv_cached(path_str: str, mtime: float) -> pd.DataFrame:
    return pd.read_csv(path_str, low_memory=False)


def load_scad_with_ops() -> pd.DataFrame:
    p = PROCESSED_DIR / "scad_events_with_ops.csv"
    df = _read_csv_cached(str(p), _mtime(p)).copy()
    df["startdate"] = pd.to_datetime(df["startdate"], errors="coerce")
    return df


def load_acled_clean() -> pd.DataFrame:
    p = PROCESSED_DIR / "acled_sa_protests_clean.csv"
    df = _read_csv_cached(str(p), _mtime(p)).copy()
    df["event_date"] = pd.to_datetime(df["event_date"], errors="coerce")
    return df


def load_dhet_clean() -> pd.DataFrame:
    p = PROCESSED_DIR / "dhet_and_reference_clean.csv"
    df = _read_csv_cached(str(p), _mtime(p)).copy()
    df["province"] = df["institution_code"].map(lambda c: INSTITUTION_GEO_LOOKUP.get(c, ("Unknown", np.nan, np.nan))[0])
    df["latitude"] = df["institution_code"].map(lambda c: INSTITUTION_GEO_LOOKUP.get(c, ("Unknown", np.nan, np.nan))[1])
    df["longitude"] = df["institution_code"].map(lambda c: INSTITUTION_GEO_LOOKUP.get(c, ("Unknown", np.nan, np.nan))[2])
    return df


def load_features_scad() -> pd.DataFrame:
    p = PROCESSED_DIR / "campusshield_features_scad.csv"
    return _read_csv_cached(str(p), _mtime(p)).copy()


def load_features_acled() -> pd.DataFrame:
    p = PROCESSED_DIR / "campusshield_features_acled.csv"
    return _read_csv_cached(str(p), _mtime(p)).copy()


def load_feature_manifest() -> pd.DataFrame:
    p = PROCESSED_DIR / "feature_manifest.csv"
    return _read_csv_cached(str(p), _mtime(p)).copy()


def load_model_metrics() -> pd.DataFrame:
    p = MODELS_DIR / "model_comparison_metrics.csv"
    return _read_csv_cached(str(p), _mtime(p)).copy()


def load_shap_scad() -> pd.DataFrame:
    p = MODELS_DIR / "shap_top_features_scad.csv"
    return _read_csv_cached(str(p), _mtime(p)).copy()


def load_shap_acled() -> pd.DataFrame:
    p = MODELS_DIR / "shap_top_features_acled.csv"
    return _read_csv_cached(str(p), _mtime(p)).copy()


def load_acled_he_hgb_summary() -> pd.DataFrame:
    p = MODELS_DIR / "acled_higher_ed_hgb_summary.csv"
    return _read_csv_cached(str(p), _mtime(p)).copy()


def load_acled_he_yearly_oof() -> pd.DataFrame:
    p = MODELS_DIR / "acled_higher_ed_yearly_oof.csv"
    return _read_csv_cached(str(p), _mtime(p)).copy()


@st.cache_resource(show_spinner=False)
def _load_pipeline_cached(model_path_str: str, cols_path_str: str, mtime_m: float, mtime_c: float) -> tuple[Any, list[str]]:
    pipe = joblib.load(model_path_str)
    cols = json.loads(Path(cols_path_str).read_text(encoding="utf-8"))
    return pipe, cols


def load_scad_pipeline() -> tuple[Any, list[str]]:
    mp = MODELS_DIR / "scad_escalation_pipeline.joblib"
    cp = MODELS_DIR / "scad_feature_cols.json"
    return _load_pipeline_cached(str(mp), str(cp), _mtime(mp), _mtime(cp))


def load_acled_pipeline() -> tuple[Any, list[str]]:
    mp = MODELS_DIR / "acled_riot_pipeline.joblib"
    cp = MODELS_DIR / "acled_feature_cols.json"
    return _load_pipeline_cached(str(mp), str(cp), _mtime(mp), _mtime(cp))


def extract_positive_class_shap(shap_vals: Any) -> np.ndarray:
    """Normalise SHAP output across 2D, 3D (n, p, 2), or list [neg, pos] shapes."""
    if isinstance(shap_vals, list):
        arr = np.asarray(shap_vals[1] if len(shap_vals) == 2 else shap_vals[0], dtype=float)
    else:
        arr = np.asarray(shap_vals, dtype=float)
        if arr.ndim == 3:
            arr = arr[:, :, 1]
    return arr


@st.cache_resource(show_spinner=False)
def _load_shap_explainer_cached(model_path_str: str, mtime_m: float, feat_mtime: float) -> tuple[Any, str]:
    pipe, cols = load_scad_pipeline()
    est = pipe.named_steps["model"]
    est_name = type(est).__name__
    if "LogisticRegression" in est_name:
        scad_df = load_features_scad()
        X_bg = scad_df[cols]
        for _, step in pipe.steps[:-1]:
            X_bg = step.transform(X_bg)
        return shap.LinearExplainer(est, X_bg), est_name
    return shap.TreeExplainer(est), est_name


def get_scad_shap_explainer() -> tuple[Any, str]:
    mp = MODELS_DIR / "scad_escalation_pipeline.joblib"
    fp = PROCESSED_DIR / "campusshield_features_scad.csv"
    return _load_shap_explainer_cached(str(mp), _mtime(mp), _mtime(fp))


def compute_single_row_shap(row_df: pd.DataFrame) -> pd.DataFrame:
    """Compute local SHAP contributions for a single SCAD feature row."""
    pipe, cols = load_scad_pipeline()
    explainer, _ = get_scad_shap_explainer()
    X_in = row_df[cols].copy()
    X_trans = X_in
    for _, step in pipe.steps[:-1]:
        X_trans = step.transform(X_trans)
    if not isinstance(X_trans, pd.DataFrame):
        X_trans = pd.DataFrame(X_trans, columns=cols, index=X_in.index)
    raw = explainer.shap_values(X_trans)
    pos = extract_positive_class_shap(raw)[0]
    return pd.DataFrame({
        "feature": cols,
        "feature_value": [float(X_trans.iloc[0][c]) for c in cols],
        "shap_value": pos,
        "abs_shap": np.abs(pos),
    }).sort_values("abs_shap", ascending=False).reset_index(drop=True)
