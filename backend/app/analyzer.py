from __future__ import annotations
import pandas as pd
import numpy as np
from typing import Optional, Dict, Any, List

NORMALIZED_COLUMNS = [
    "id",
    "date",
    "amount",
    "description",
    "category",
    "normalized_merchant",
    "is_small",
    "notes",
    "llm_reasoning",
]

def _safe_parse_date(s):
    try:
        return pd.to_datetime(s, errors="coerce")
    except Exception:
        return pd.NaT

def normalize_dataframe(
    df: pd.DataFrame,
    amount_col: str,
    description_col: str,
    date_col: Optional[str] = None,
    category_col: Optional[str] = None,
) -> pd.DataFrame:
    out = pd.DataFrame()
    out["id"] = np.arange(len(df))
    out["amount"] = pd.to_numeric(df[amount_col], errors="coerce").fillna(0.0)
    out["description"] = df[description_col].astype(str).fillna("")
    if date_col and date_col in df.columns:
        out["date"] = df[date_col].apply(_safe_parse_date)
    else:
        out["date"] = pd.NaT
    if category_col and category_col in df.columns:
        out["category"] = df[category_col].astype(str).fillna("Uncategorized")
    else:
        out["category"] = "Uncategorized"

    # Simple merchant normalization
    out["normalized_merchant"] = (
        out["description"]
        .str.lower()
        .str.replace(r"[^a-z0-9\s]", "", regex=True)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )

    out["is_small"] = False
    out["notes"] = ""
    out["llm_reasoning"] = ""

    # Reorder columns for consistency
    out = out[["id","date","amount","description","category","normalized_merchant","is_small","notes","llm_reasoning"]]
    return out

def detect_small_transactions(df: pd.DataFrame, small_min: float = 2.0, small_max: float = 15.0) -> pd.DataFrame:
    df = df.copy()
    df["is_small"] = df["amount"].abs().between(small_min, small_max, inclusive="both")
    return df

def cluster_small_spends(df: pd.DataFrame) -> List[Dict[str, Any]]:
    smalls = df[df["is_small"]].copy()
    if smalls.empty:
        return []
    grp = smalls.groupby("normalized_merchant")["amount"]
    stats = grp.agg(count="count", avg=lambda s: s.abs().mean(), total=lambda s: s.abs().sum()).reset_index()
    stats = stats.sort_values(["count","total"], ascending=[False, False])
    # Map to display merchant names (capitalize simple words)
    def pretty(name: str) -> str:
        if not isinstance(name, str) or not name:
            return "Unknown"
        return " ".join(w.capitalize() for w in name.split())
    stats["merchant"] = stats["normalized_merchant"].apply(pretty)
    return stats[["merchant","count","avg","total"]].to_dict(orient="records")

def compute_totals(df: pd.DataFrame) -> Dict[str, float]:
    overall = float(df["amount"].abs().sum())
    small_total = float(df.loc[df["is_small"], "amount"].abs().sum())
    small_pct = (small_total / overall) if overall > 0 else 0.0
    return {"overall": overall, "small_total": small_total, "small_pct": small_pct}
