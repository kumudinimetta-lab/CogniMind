import pandas as pd
import numpy as np
import json
import os
from datetime import datetime

# ── CONSTANTS ──────────────────────────────────────────────────────────────────

SURVEY_PATH = "data/survey_responses.csv"
GAME_PATH   = "data/game_sessions.json"
OUTPUT_PATH = "data/processed_features.csv"

SLIDER_COLS = [
    "attention", "impulse", "working_mem", "emotional",
    "reasoning", "task_persist", "iq", "eq"
]

BEHAVIOR_COLS = [
    "fidget", "blurt", "organize", "memory_obs",
    "emotion_hyper", "spontaneous"
]

BEHAVIOR_MAP = {
    "Never": 0, "Rarely": 1, "Sometimes": 2, "Often": 3, "Always": 4
}

GAME_NUMERIC_COLS = [
    "score", "coins", "bomb_hits", "correct_answers",
    "wrong_answers", "impulse_events", "session_duration", "accuracy_pct"
]


# ── FUNCTION 1: load_survey ────────────────────────────────────────────────────

def load_survey() -> pd.DataFrame:
    """
    Load the survey_responses.csv file into a DataFrame.
    Raises FileNotFoundError if the file does not exist.
    Drops fully duplicate rows and strips whitespace from string columns.
    """
    if not os.path.exists(SURVEY_PATH):
        raise FileNotFoundError(
            "Survey data not found. Run survey_app.py first."
        )

    df = pd.read_csv(SURVEY_PATH)

    # Drop completely duplicate rows
    df = df.drop_duplicates()

    # Strip leading/trailing whitespace from all string (object) columns
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].str.strip()

    return df


# ── FUNCTION 2: load_game ──────────────────────────────────────────────────────

def load_game() -> pd.DataFrame:
    """
    Load game_sessions.json into a DataFrame.
    If the file does not exist, prints a warning and returns an empty DataFrame
    with the expected columns.
    """
    if not os.path.exists(GAME_PATH):
        print("Warning: game_sessions.json not found. Game columns will be NaN.")
        return pd.DataFrame(columns=GAME_NUMERIC_COLS + ["timestamp"])

    with open(GAME_PATH, "r", encoding="utf-8") as f:
        content = f.read().strip()

    if not content:
        print("Warning: game_sessions.json is empty. Game columns will be NaN.")
        return pd.DataFrame(columns=GAME_NUMERIC_COLS + ["timestamp"])

    try:
        raw = json.loads(content)
    except json.JSONDecodeError as exc:
        print(f"Warning: game_sessions.json is not valid JSON ({exc}). Game columns will be NaN.")
        return pd.DataFrame(columns=GAME_NUMERIC_COLS + ["timestamp"])

    # The Unity DataExporter wraps sessions in {"sessions": [...]}
    # Support both that wrapper format and a bare JSON array
    if isinstance(raw, dict) and "sessions" in raw:
        records = raw["sessions"]
    elif isinstance(raw, list):
        records = raw
    else:
        print("Warning: Unexpected game_sessions.json format. Game columns will be NaN.")
        return pd.DataFrame(columns=GAME_NUMERIC_COLS + ["timestamp"])

    df = pd.json_normalize(records)
    return df


# ── FUNCTION 3: clean_survey ───────────────────────────────────────────────────

def clean_survey(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and enrich the survey DataFrame:
      1. Fill missing slider values with column median.
      2. Clip slider values to [1, 10].
      3. Normalise sliders to [0, 1] → *_n columns.
      4. Encode behavioral columns via BEHAVIOR_MAP → *_n columns.
      5. Compute attention_deficit_score (0–1, higher = more deficit).
      6. Classify into attention_level categories.
    """
    df = df.copy()

    # Step 1 — Fill missing slider values with column median
    for col in SLIDER_COLS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
            df[col] = df[col].fillna(df[col].median())

    # Step 2 — Clip slider values to valid range [1, 10]
    for col in SLIDER_COLS:
        if col in df.columns:
            df[col] = df[col].clip(lower=1, upper=10)

    # Step 3 — Normalise sliders to [0, 1]: norm = (value - 1) / 9
    normalized_slider_names = [col + "_n" for col in SLIDER_COLS]
    for col, norm_col in zip(SLIDER_COLS, normalized_slider_names):
        if col in df.columns:
            df[norm_col] = (df[col] - 1) / 9.0

    # Step 4 — Encode behavioral columns using BEHAVIOR_MAP
    for col in BEHAVIOR_COLS:
        norm_col = col + "_n"
        if col in df.columns:
            df[norm_col] = df[col].map(BEHAVIOR_MAP)
            # Fill any unmapped values with the mode-mapped median (2 = Sometimes)
            df[norm_col] = df[norm_col].fillna(2)

    # Step 5 — Compute composite attention deficit score
    # All required normalised columns must exist; default to 0.5 if missing
    def _get(frame, col):
        return frame[col] if col in frame.columns else pd.Series(0.5, index=frame.index)

    df["attention_deficit_score"] = 1.0 - (
        0.30 * _get(df, "attention_n") +
        0.25 * _get(df, "impulse_n") +
        0.20 * _get(df, "working_mem_n") +
        0.15 * _get(df, "emotional_n") +
        0.10 * _get(df, "task_persist_n")
    )

    # Step 6 — Classify attention level
    def classify_attention(score: float) -> str:
        if score < 0.35:
            return "Low Risk"
        elif score < 0.60:
            return "Moderate Deficit"
        else:
            return "High Deficit"

    df["attention_level"] = df["attention_deficit_score"].apply(classify_attention)

    return df


# ── FUNCTION 4: clean_game ─────────────────────────────────────────────────────

def clean_game(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and normalise the game session DataFrame.
    Returns the DataFrame unchanged if it is empty.
    """
    if df.empty:
        return df

    df = df.copy()

    # Fill missing numeric values with 0
    for col in GAME_NUMERIC_COLS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
        else:
            df[col] = 0

    # Clip accuracy_pct to valid range [0, 100]
    df["accuracy_pct"] = df["accuracy_pct"].clip(lower=0, upper=100)

    # Min-max normalise score → score_n
    score_min = df["score"].min()
    score_max = df["score"].max()
    if score_min == score_max:
        df["score_n"] = 0.5
    else:
        df["score_n"] = (df["score"] - score_min) / (score_max - score_min)

    # Min-max normalise session_duration → duration_n
    dur_min = df["session_duration"].min()
    dur_max = df["session_duration"].max()
    if dur_min == dur_max:
        df["duration_n"] = 0.5
    else:
        df["duration_n"] = (
            (df["session_duration"] - dur_min) / (dur_max - dur_min)
        )

    return df


# ── FUNCTION 5: merge_data ─────────────────────────────────────────────────────

def merge_data(survey_df: pd.DataFrame, game_df: pd.DataFrame) -> pd.DataFrame:
    """
    Merge the cleaned survey and game DataFrames into a single unified frame.

    Survey side:  one row per student — the most recent submission.
    Game side:    the single most recent session is broadcast to all rows
                  (students share the same game context in this version).
    """
    survey_df = survey_df.copy()

    # Keep only the most recent survey row per student
    if "timestamp" in survey_df.columns:
        survey_df["timestamp"] = pd.to_datetime(
            survey_df["timestamp"], errors="coerce"
        )
        survey_df = (
            survey_df
            .sort_values("timestamp", ascending=False)
            .drop_duplicates(subset="name", keep="first")
            .reset_index(drop=True)
        )

    game_cols_to_add = GAME_NUMERIC_COLS + ["score_n", "duration_n"]

    if not game_df.empty:
        # Take the single most recent game session
        if "timestamp" in game_df.columns:
            game_df["timestamp"] = pd.to_datetime(
                game_df["timestamp"], errors="coerce"
            )
            game_df = game_df.sort_values("timestamp", ascending=False)

        latest_session = game_df.iloc[0]

        for col in game_cols_to_add:
            if col in game_df.columns:
                survey_df[col] = latest_session.get(col, np.nan)
            else:
                survey_df[col] = np.nan
    else:
        for col in game_cols_to_add:
            survey_df[col] = np.nan

    return survey_df


# ── FUNCTION 6: run_preprocessing ─────────────────────────────────────────────

def run_preprocessing() -> pd.DataFrame:
    """
    Full pipeline:
      load → clean → merge → save → summarise.
    Returns the final merged DataFrame.
    """
    # Survey
    survey_raw    = load_survey()
    survey_clean  = clean_survey(survey_raw)

    # Game
    game_raw      = load_game()
    game_clean    = clean_game(game_raw)

    # Merge
    final_df = merge_data(survey_clean, game_clean)

    # Save
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    final_df.to_csv(OUTPUT_PATH, index=False)

    # Summary
    print("Preprocessing complete.")
    print(f"Students processed: {len(final_df)}")
    print(f"Columns in output: {list(final_df.columns)}")
    print(f"Saved to: {OUTPUT_PATH}")

    return final_df


# ── MAIN BLOCK ─────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    df = run_preprocessing()
    print(df.to_string())
