import pandas as pd
import numpy as np
import json
import os
from datetime import datetime

# ── CONSTANTS ──────────────────────────────────────────────────────────────────

FEATURES_PATH   = "data/processed_features.csv"
PLANS_PATH      = "data/cbt_plans.json"
GAME_PATH       = "data/game_sessions.json"
FEEDBACK_PATH   = "data/feedback_report.json"
DIFFICULTY_PATH = "data/game_difficulty.json"

# ── DIFFICULTY CONFIG ──────────────────────────────────────────────────────────

DIFFICULTY_CONFIG = {
    "easy": {
        "coin_speed":                2.0,
        "bomb_speed":                2.5,
        "spawn_rate_frames":         100,
        "question_every_n_coins":    3,
        "time_limit_seconds":        90,
        "description": "Slower speed, more time, questions every 3 coins."
    },
    "medium": {
        "coin_speed":                3.0,
        "bomb_speed":                3.5,
        "spawn_rate_frames":         80,
        "question_every_n_coins":    5,
        "time_limit_seconds":        60,
        "description": "Standard speed and timing."
    },
    "hard": {
        "coin_speed":                4.5,
        "bomb_speed":                5.0,
        "spawn_rate_frames":         55,
        "question_every_n_coins":    5,
        "time_limit_seconds":        45,
        "description": "Fast speed, less time, higher pressure."
    },
}


# ── FUNCTION 1: load_all_data ──────────────────────────────────────────────────

def load_all_data() -> tuple[pd.DataFrame, list, list]:
    """
    Load all three data sources.
    - features_df  : raises FileNotFoundError if missing
    - plans_list   : raises FileNotFoundError if missing
    - game_sessions: returns [] if missing (non-fatal)
    """
    if not os.path.exists(FEATURES_PATH):
        raise FileNotFoundError(
            f"Processed features not found at '{FEATURES_PATH}'. "
            "Run preprocess.py first."
        )

    if not os.path.exists(PLANS_PATH):
        raise FileNotFoundError(
            f"CBT plans not found at '{PLANS_PATH}'. "
            "Run cbt_engine.py first."
        )

    features_df = pd.read_csv(FEATURES_PATH)

    with open(PLANS_PATH, "r", encoding="utf-8") as f:
        plans_list = json.load(f)

    game_sessions = []
    if os.path.exists(GAME_PATH):
        try:
            with open(GAME_PATH, "r", encoding="utf-8") as f:
                content = f.read().strip()
            if content:
                raw = json.loads(content)
                if isinstance(raw, dict) and "sessions" in raw:
                    game_sessions = raw["sessions"]
                elif isinstance(raw, list):
                    game_sessions = raw
        except (json.JSONDecodeError, KeyError):
            game_sessions = []

    return features_df, plans_list, game_sessions


# ── FUNCTION 2: compute_progress ──────────────────────────────────────────────

def compute_progress(
    student_name:   str,
    features_df:    pd.DataFrame,
    game_sessions:  list,
) -> dict:
    """
    Compare the student's most recent survey session against their previous
    one to compute a directional progress trend.

    Returns a dict with: sessions_count, trend, deficit_score_change,
    accuracy_change, impulse_change, message.
    """
    student_rows = features_df[features_df["name"] == student_name].copy()

    if "timestamp" in student_rows.columns:
        student_rows["timestamp"] = pd.to_datetime(
            student_rows["timestamp"], errors="coerce"
        )
        student_rows = student_rows.sort_values("timestamp", ascending=True)

    sessions_count = len(student_rows)

    if sessions_count < 2:
        return {
            "sessions_count":      sessions_count,
            "trend":               "insufficient_data",
            "deficit_score_change": None,
            "accuracy_change":     None,
            "impulse_change":      None,
            "message": (
                "Only one session recorded. "
                "Need more sessions to compute progress."
            ),
        }

    recent_row   = student_rows.iloc[-1]
    previous_row = student_rows.iloc[-2]

    def _score(row, col, default=0.5):
        if col in row.index and pd.notna(row[col]):
            return float(row[col])
        return float(default)

    deficit_score_change = (
        _score(recent_row,   "attention_deficit_score") -
        _score(previous_row, "attention_deficit_score")
    )

    # ── Game session deltas (optional) ─────────────────────────────────────────
    accuracy_change = None
    impulse_change  = None

    if game_sessions:
        game_df = pd.DataFrame(game_sessions)
        if "timestamp" in game_df.columns:
            game_df["timestamp"] = pd.to_datetime(
                game_df["timestamp"], errors="coerce"
            )
            game_df = game_df.sort_values("timestamp", ascending=True)

        if len(game_df) >= 2:
            recent_game   = game_df.iloc[-1]
            previous_game = game_df.iloc[-2]

            if "accuracy_pct" in game_df.columns:
                acc_r = float(recent_game["accuracy_pct"])   if pd.notna(recent_game.get("accuracy_pct"))   else 0.0
                acc_p = float(previous_game["accuracy_pct"]) if pd.notna(previous_game.get("accuracy_pct")) else 0.0
                accuracy_change = round(acc_r - acc_p, 2)

            if "impulse_events" in game_df.columns:
                imp_r = float(recent_game["impulse_events"])   if pd.notna(recent_game.get("impulse_events"))   else 0.0
                imp_p = float(previous_game["impulse_events"]) if pd.notna(previous_game.get("impulse_events")) else 0.0
                impulse_change = round(imp_r - imp_p, 2)

    # ── Trend determination ────────────────────────────────────────────────────
    if deficit_score_change <= -0.05:
        trend = "improving"
    elif deficit_score_change >= 0.05:
        trend = "worsening"
    else:
        trend = "stable"

    # ── Human-readable message ─────────────────────────────────────────────────
    direction = "improved" if deficit_score_change < 0 else "worsened" if deficit_score_change > 0 else "unchanged"
    message_parts = [
        f"Deficit score {direction} by {abs(deficit_score_change):.3f} "
        f"over {sessions_count} sessions (trend: {trend})."
    ]
    if accuracy_change is not None:
        acc_dir = "up" if accuracy_change >= 0 else "down"
        message_parts.append(
            f"Game accuracy {acc_dir} by {abs(accuracy_change):.1f}%."
        )
    if impulse_change is not None:
        imp_dir = "fewer" if impulse_change <= 0 else "more"
        message_parts.append(
            f"{abs(int(impulse_change))} {imp_dir} impulse events in game."
        )
    message = " ".join(message_parts)

    return {
        "sessions_count":       sessions_count,
        "trend":                trend,
        "deficit_score_change": round(deficit_score_change, 4),
        "accuracy_change":      accuracy_change,
        "impulse_change":       impulse_change,
        "message":              message,
    }


# ── FUNCTION 3: determine_difficulty ──────────────────────────────────────────

def determine_difficulty(student_plan: dict, progress: dict) -> str:
    """
    Choose a game difficulty level for the student based on their CBT plan
    and current progress trend.

    Returns: "easy", "medium", or "hard"
    """
    trend           = progress.get("trend", "insufficient_data")
    attention_level = student_plan.get("attention_level", "High Deficit")
    deficit_score   = float(student_plan.get("deficit_score") or 0.5)

    # Rule 1 — Worsening always gets easiest difficulty
    if trend == "worsening":
        return "easy"

    # Rule 2 — Insufficient data: base on attention level
    if trend == "insufficient_data":
        if attention_level == "Low Risk":
            return "medium"
        elif attention_level == "Moderate Deficit":
            return "medium"
        else:                          # High Deficit
            return "easy"

    # Rule 3 — Improving: reward with harder but guard high-deficit students
    if trend == "improving":
        if deficit_score < 0.35:
            return "hard"
        else:                          # 0.35–1.0 (medium or high deficit)
            return "medium"

    # Rule 4 — Stable: base on attention level
    if trend == "stable":
        if attention_level == "Low Risk":
            return "hard"
        elif attention_level == "Moderate Deficit":
            return "medium"
        else:                          # High Deficit
            return "easy"

    return "medium"                    # Fallback


# ── FUNCTION 4: should_update_cbt_plan ────────────────────────────────────────

def should_update_cbt_plan(student_plan: dict, progress: dict) -> dict:
    """
    Evaluate whether the student's CBT plan should be refreshed based on
    progress indicators.

    Returns dict with "update_needed" (bool) and "reason" (str).
    """
    trend               = progress.get("trend")
    sessions_count      = progress.get("sessions_count", 0)
    deficit_change      = progress.get("deficit_score_change")

    # Condition 1 — Regression detected
    if trend == "worsening":
        return {
            "update_needed": True,
            "reason": "Student is regressing. CBT plan should be intensified.",
        }

    # Condition 2 — Significant improvement (≥ 0.10 point drop in deficit)
    if (
        trend == "improving"
        and deficit_change is not None
        and deficit_change <= -0.10
    ):
        return {
            "update_needed": True,
            "reason": (
                "Significant improvement detected. "
                "CBT plan can be progressed to next level."
            ),
        }

    # Condition 3 — Long-running stable plateau
    if sessions_count >= 5 and trend == "stable":
        return {
            "update_needed": True,
            "reason": (
                "5+ sessions with no change. "
                "New techniques should be introduced."
            ),
        }

    return {
        "update_needed": False,
        "reason": "Current plan is appropriate. Continue as scheduled.",
    }


# ── FUNCTION 5: save_difficulty_config ────────────────────────────────────────

def save_difficulty_config(student_name: str, difficulty_level: str) -> None:
    """
    Persist the chosen difficulty configuration for a student to
    game_difficulty.json so that the Unity DataExporter.cs can read it.
    """
    entry = {
        "student_name":  student_name,
        "difficulty":    difficulty_level,
        "config":        DIFFICULTY_CONFIG[difficulty_level],
        "generated_at":  datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "note": (
            "Read by Unity DataExporter.cs at game start "
            "to set initial difficulty."
        ),
    }

    all_configs: dict = {}
    if os.path.exists(DIFFICULTY_PATH):
        try:
            with open(DIFFICULTY_PATH, "r", encoding="utf-8") as f:
                content = f.read().strip()
            if content:
                all_configs = json.loads(content)
                if not isinstance(all_configs, dict):
                    all_configs = {}
        except (json.JSONDecodeError, ValueError):
            all_configs = {}

    all_configs[student_name] = entry

    os.makedirs(os.path.dirname(DIFFICULTY_PATH) or ".", exist_ok=True)
    with open(DIFFICULTY_PATH, "w", encoding="utf-8") as f:
        json.dump(all_configs, f, indent=2)

    print(f"Difficulty set to '{difficulty_level}' for {student_name}")


# ── FUNCTION 6: run_feedback_loop ─────────────────────────────────────────────

def run_feedback_loop() -> list[dict]:
    """
    Full adaptive feedback pipeline:
      load → for each student: compute progress → choose difficulty
             → evaluate CBT update → save difficulty → build report
      → save feedback report → print summary.

    Returns the list of feedback entry dicts.
    """
    features_df, plans_list, game_sessions = load_all_data()

    # Build a lookup dict: student_name → plan
    plan_lookup = {p["student_name"]: p for p in plans_list}

    student_names = features_df["name"].dropna().unique().tolist()
    feedback_entries: list[dict] = []

    for name in student_names:
        if name not in plan_lookup:
            print(f"Warning: No CBT plan found for '{name}'. Skipping.")
            continue

        plan = plan_lookup[name]

        # Step 1 — Compute progress
        progress = compute_progress(name, features_df, game_sessions)

        # Step 2 — Determine game difficulty
        difficulty_level = determine_difficulty(plan, progress)

        # Step 3 — Evaluate whether CBT plan needs updating
        cbt_update = should_update_cbt_plan(plan, progress)

        # Step 4 — Save difficulty config to JSON for Unity
        save_difficulty_config(name, difficulty_level)

        # Step 5 — Build feedback entry
        entry = {
            "student_name":      name,
            "generated_at":      datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "attention_level":   plan.get("attention_level", "N/A"),
            "deficit_score":     plan.get("deficit_score"),
            "progress":          progress,
            "difficulty_level":  difficulty_level,
            "difficulty_config": DIFFICULTY_CONFIG[difficulty_level],
            "cbt_update":        cbt_update,
        }
        feedback_entries.append(entry)

        # Step 6 — Print per-student summary
        trend       = progress["trend"]
        update_flag = cbt_update["update_needed"]
        print(
            f"{name} | {plan.get('attention_level','N/A')} | "
            f"trend: {trend} | difficulty: {difficulty_level} | "
            f"update: {update_flag}"
        )

    # Save full report
    os.makedirs(os.path.dirname(FEEDBACK_PATH) or ".", exist_ok=True)
    with open(FEEDBACK_PATH, "w", encoding="utf-8") as f:
        json.dump(feedback_entries, f, indent=2, default=str)

    print(f"Feedback loop complete. {len(feedback_entries)} students processed.")
    print(f"Reports saved to {FEEDBACK_PATH}")
    print(f"Difficulty configs saved to {DIFFICULTY_PATH}")

    return feedback_entries


# ── MAIN BLOCK ─────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    feedback = run_feedback_loop()
