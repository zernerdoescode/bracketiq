"""
BracketIQ — Matchup prediction model and data loading.
Reads KenPom ratings from Neon (bracketiq_kenpom_ratings) with parquet fallback.
"""
from __future__ import annotations

import glob
import json
import os
import sys
from functools import lru_cache
from pathlib import Path
from typing import Optional

import pandas as pd
import sqlalchemy
from scipy.stats import norm

from dotenv import load_dotenv

from team_config import TOURNAMENT_TEAMS

MARGIN_SIGMA = 11.5
MAX_MARGIN = 28.0
LEAGUE_AVG_TEMPO = 67.0

_BACKEND = Path(__file__).resolve().parent.parent / "backend"
_DB_UPDATE = Path(os.environ.get("DB_UPDATE_ROOT", str(Path(__file__).resolve().parent.parent.parent / "db_update_clone" / "bracketiq")))
_CACHE_DIR = _BACKEND / "app" / "data" / "cache"
_ALIASES_PATH = _BACKEND / "data" / "kenpom_aliases.json"

# Load .env from backend, db_update, or bracketiq dir
for _env_path in [_BACKEND / ".env", _DB_UPDATE / ".env", Path(__file__).resolve().parent / ".env"]:
    if _env_path.exists():
        load_dotenv(_env_path)
        break


def _get_engine() -> Optional[sqlalchemy.Engine]:
    url = os.getenv("DB_URL") or os.getenv("NEON_DATABASE_URL")
    if not url:
        return None
    return sqlalchemy.create_engine(url)


def _clean_numeric_col(series: pd.Series) -> pd.Series:
    """Handle KenPom values like '120.3 25' (value+rank), '+38.90', '+.049'."""
    def _parse(val):
        if pd.isna(val):
            return val
        if isinstance(val, (int, float)):
            return float(val)
        s = str(val).strip()
        if not s:
            return None
        # Take first whitespace-delimited token (drops rank suffix like "120.3 25")
        s = s.split()[0]
        # Strip leading + (Python float() handles - but not bare +)
        s = s.lstrip("+")
        try:
            return float(s)
        except (ValueError, TypeError):
            return None
    return series.apply(_parse)


def _load_from_neon() -> Optional[pd.DataFrame]:
    engine = _get_engine()
    if engine is None:
        return None
    try:
        df = pd.read_sql("SELECT * FROM bracketiq_kenpom_ratings", engine)
        if df.empty:
            return None
        return df
    except Exception as exc:
        print(f"[matchup_model] Neon read failed: {exc}", file=sys.stderr)
        return None


def _load_from_parquet() -> Optional[pd.DataFrame]:
    search_dirs = [
        _CACHE_DIR,
        _DB_UPDATE / "app" / "data" / "cache",
    ]
    for d in search_dirs:
        pattern = str(d / "pomeroy_ratings_*_2026_*.parquet")
        files = sorted(glob.glob(pattern), reverse=True)
        if files:
            try:
                print(f"[matchup_model] Loading parquet: {files[0]}", file=sys.stderr)
                return pd.read_parquet(files[0])
            except Exception as exc:
                print(f"[matchup_model] Parquet read failed: {exc}", file=sys.stderr)
    return None


def _load_aliases() -> dict[str, list[str]]:
    if _ALIASES_PATH.exists():
        try:
            with open(_ALIASES_PATH, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}


@lru_cache(maxsize=1)
def load_ratings() -> pd.DataFrame:
    """Load KenPom ratings from Neon, falling back to parquet."""
    df = _load_from_neon()
    if df is None:
        df = _load_from_parquet()
    if df is None:
        raise RuntimeError(
            "Cannot load ratings from Neon or parquet. "
            "Set DB_URL / NEON_DATABASE_URL or place a pomeroy_ratings parquet in app/data/cache/."
        )

    # Normalize column names — Neon lowercases and may use underscores
    ALIASES = {
        "Team": ["team"],
        "Conf": ["conf", "conference"],
        "Rk": ["rk", "rank"],
        "AdjO": ["adjo", "adj_oe"],
        "AdjD": ["adjd", "adj_de"],
        "AdjT": ["adjt", "adj_tempo"],
        "AdjEM": ["adjem", "adj_em"],
        "Luck": ["luck"],
        "SOS_AdjEM": ["sos_adjem", "sosadjem", "sos", "sos_adj_em"],
        "OppO": ["oppo", "opp_o"],
        "OppD": ["oppd", "opp_d"],
        "NCSOS_AdjEM": ["ncsos_adjem", "ncsosadjem", "ncsos_adj_em", "ncsos"],
    }
    lower_cols = {c.lower().strip(): c for c in df.columns}
    col_map = {}
    for canonical, aliases in ALIASES.items():
        for alias in aliases:
            if alias in lower_cols:
                col_map[lower_cols[alias]] = canonical
                break
    df = df.rename(columns=col_map)

    numeric_cols = ["Rk", "AdjO", "AdjD", "AdjT", "AdjEM", "Luck", "SOS_AdjEM", "OppO", "OppD", "NCSOS_AdjEM"]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = _clean_numeric_col(df[col])

    if "Team" in df.columns:
        df["Team"] = df["Team"].astype(str).str.strip()

    return df


def _resolve_kenpom_name(kenpom_name: str, ratings_df: pd.DataFrame) -> Optional[str]:
    """Fuzzy-resolve a KenPom name against the Team column."""
    teams = ratings_df["Team"].tolist()

    # Exact match
    if kenpom_name in teams:
        return kenpom_name

    # Case-insensitive
    lower_map = {t.lower(): t for t in teams}
    if kenpom_name.lower() in lower_map:
        return lower_map[kenpom_name.lower()]

    # Substring (e.g. "McNeese St." matches "McNeese")
    for t in teams:
        if kenpom_name.lower() in t.lower() or t.lower() in kenpom_name.lower():
            return t

    # Check aliases
    aliases = _load_aliases()
    for canonical, alias_list in aliases.items():
        if kenpom_name in alias_list or kenpom_name.lower() in [a.lower() for a in alias_list]:
            if canonical in teams:
                return canonical
            if canonical.lower() in lower_map:
                return lower_map[canonical.lower()]

    return None


def validate_teams() -> dict[str, Optional[str]]:
    """
    At startup, resolve every tournament team's KenPom name against the ratings.
    Returns {display_name: resolved_kenpom_name_or_None}.
    """
    df = load_ratings()
    resolved = {}
    for display, kp_name in TOURNAMENT_TEAMS.items():
        actual = _resolve_kenpom_name(kp_name, df)
        if actual is None:
            print(f"[WARNING] Unresolved team: {display} -> '{kp_name}' not found in ratings", file=sys.stderr)
        resolved[display] = actual
    return resolved


def get_team_stats(kenpom_name: str) -> Optional[dict]:
    """Look up a team's stats from the ratings table, returns dict or None."""
    df = load_ratings()
    resolved = _resolve_kenpom_name(kenpom_name, df)
    if resolved is None:
        return None
    row = df[df["Team"] == resolved].iloc[0]

    def _safe(col, default=0.0):
        v = row.get(col)
        if v is None or pd.isna(v):
            return default
        return float(v)

    adj_em = _safe("AdjEM", 0.0)
    luck = _safe("Luck", 0.0)

    # SOS approximation: AdjEM already accounts for schedule; Luck measures
    # over/under-performance vs efficiency. Higher AdjEM with lower Luck
    # implies genuinely strong play against a tough schedule.
    # We use (AdjEM - Luck*100) as a rough SOS proxy when the column is absent.
    sos = _safe("SOS_AdjEM", None)
    if sos is None:
        sos = round(adj_em - luck * 100, 1) if luck != 0 else round(adj_em * 0.4, 1)

    return {
        "Team": resolved,
        "Conf": row.get("Conf", ""),
        "Rk": int(_safe("Rk", 999)),
        "AdjO": _safe("AdjO", 100.0),
        "AdjD": _safe("AdjD", 100.0),
        "AdjT": _safe("AdjT", LEAGUE_AVG_TEMPO),
        "AdjEM": adj_em,
        "Luck": luck,
        "SOS_AdjEM": sos,
        "OppO": _safe("OppO", 0.0),
        "OppD": _safe("OppD", 0.0),
        "NCSOS_AdjEM": _safe("NCSOS_AdjEM", 0.0),
    }


def apply_user_weights(
    base_eff_margin: float,
    team_a: dict,
    team_b: dict,
    weights: dict,
) -> float:
    """Adjust the base efficiency margin based on user slider preferences."""
    off_weight = weights.get("off_weight", 1.0)
    def_weight = weights.get("def_weight", 1.0)

    # Offensive advantage: difference in offensive efficiency (higher AdjO = better)
    off_advantage = team_a["AdjO"] - team_b["AdjO"]
    # Defensive advantage: difference in defensive efficiency (LOWER AdjD = better,
    # so we flip the sign: team with lower AdjD gets a positive advantage)
    def_advantage = team_b["AdjD"] - team_a["AdjD"]

    weighted_margin = (off_weight * off_advantage) + (def_weight * def_advantage)

    # SOS adjustment
    sos_adj = weights.get("sos_adj", 0)
    if sos_adj != 0:
        sos_a = team_a.get("SOS_AdjEM", 0) or 0
        sos_b = team_b.get("SOS_AdjEM", 0) or 0
        sos_diff = sos_a - sos_b
        weighted_margin += sos_adj * (sos_diff / 12.0)

    # Manual nudge
    nudge = weights.get("nudge", 0)
    weighted_margin += nudge

    return weighted_margin


def predict_neutral(team_a: dict, team_b: dict, weights: dict) -> dict:
    """
    Neutral-court prediction.
    team_a, team_b: dicts from get_team_stats().
    weights: user slider values.
    """
    # AdjEM_a - AdjEM_b: positive means Team A is better
    # (AdjO - AdjD) is efficiency margin; lower AdjD = better defense
    base_eff_margin = (team_a["AdjO"] - team_a["AdjD"]) - (team_b["AdjO"] - team_b["AdjD"])
    eff_margin = apply_user_weights(base_eff_margin, team_a, team_b, weights)

    base_tempo = (team_a["AdjT"] + team_b["AdjT"]) / 2.0
    tempo = base_tempo + weights.get("tempo_pref", 0)

    predicted_margin = eff_margin * (tempo / 100.0)
    predicted_margin = max(-MAX_MARGIN, min(MAX_MARGIN, predicted_margin))

    effective_sigma = MARGIN_SIGMA + weights.get("chaos", 0)
    win_prob_a = float(norm.cdf(predicted_margin / effective_sigma))

    # Each team's expected scoring rate against the opponent's defense
    score_a_rate = (team_a["AdjO"] + team_b["AdjD"]) / 2.0
    score_b_rate = (team_b["AdjO"] + team_a["AdjD"]) / 2.0
    predicted_total = tempo * (score_a_rate + score_b_rate) / 100.0
    score_a = (predicted_total / 2.0) + (predicted_margin / 2.0)
    score_b = (predicted_total / 2.0) - (predicted_margin / 2.0)

    return {
        "predicted_margin": round(predicted_margin, 1),
        "win_prob_a": round(win_prob_a, 4),
        "win_prob_b": round(1 - win_prob_a, 4),
        "predicted_score_a": round(max(score_a, 40), 1),
        "predicted_score_b": round(max(score_b, 40), 1),
        "predicted_total": round(predicted_total, 1),
        "tempo": round(tempo, 1),
        "eff_margin_per_100": round(eff_margin, 2),
        "effective_sigma": round(effective_sigma, 1),
    }
