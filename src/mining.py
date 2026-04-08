import pandas as pd
import numpy as np
import json
import os
from datetime import datetime
from mlxtend.frequent_patterns import apriori, association_rules
from mlxtend.preprocessing import TransactionEncoder

# ── CONSTANTS ──────────────────────────────────────────────────────────────────

INPUT_PATH  = "data/processed_features.csv"
OUTPUT_PATH = "data/mining_results.json"

MIN_SUPPORT    = 0.4
MIN_CONFIDENCE = 0.7
MIN_LIFT       = 1.0


# ── FUNCTION 1: load_features ──────────────────────────────────────────────────

def load_features() -> pd.DataFrame:
    """
    Load the processed feature matrix from processed_features.csv.
    Raises FileNotFoundError if the file does not exist.
    """
    if not os.path.exists(INPUT_PATH):
        raise FileNotFoundError(
            "Processed features not found. Run preprocess.py first."
        )
    return pd.read_csv(INPUT_PATH)


# ── FUNCTION 2: binarize_features ─────────────────────────────────────────────

def binarize_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convert the continuous normalized feature columns into binary (bool)
    columns suitable for Apriori. Each rule encodes a semantically meaningful
    threshold (LOW / HIGH / FREQ / DIFF / POOR / HYPER).

    Columns are silently skipped when their source column is missing from df
    (e.g., game columns absent in survey-only data).
    """
    binary: dict[str, pd.Series] = {}

    def _has(col: str) -> bool:
        return col in df.columns

    # ── Slider normalised columns (0–1 range; 0.5 is the threshold) ────────────
    if _has("attention_n"):
        binary["attention_LOW"]    = df["attention_n"] < 0.5
    if _has("impulse_n"):
        binary["impulse_LOW"]      = df["impulse_n"] < 0.5
    if _has("working_mem_n"):
        binary["working_mem_LOW"]  = df["working_mem_n"] < 0.5
    if _has("emotional_n"):
        binary["emotional_LOW"]    = df["emotional_n"] < 0.5
    if _has("reasoning_n"):
        binary["reasoning_HIGH"]   = df["reasoning_n"] >= 0.5
    if _has("task_persist_n"):
        binary["task_persist_LOW"] = df["task_persist_n"] < 0.5
    if _has("iq_n"):
        binary["iq_HIGH"]          = df["iq_n"] >= 0.5
    if _has("eq_n"):
        binary["eq_HIGH"]          = df["eq_n"] >= 0.5

    # ── Behaviour encoded columns (0–4; >= 2 means at least "Sometimes") ───────
    if _has("fidget_n"):
        binary["fidget_FREQ"]    = df["fidget_n"] >= 2
    if _has("blurt_n"):
        binary["blurt_FREQ"]     = df["blurt_n"] >= 2
    if _has("organize_n"):
        binary["organize_DIFF"]  = df["organize_n"] >= 2
    if _has("memory_obs_n"):
        binary["memory_POOR"]    = df["memory_obs_n"] >= 2
    if _has("emotion_hyper_n"):
        binary["emotion_HYPER"]  = df["emotion_hyper_n"] >= 2

    # ── Game session columns (optional — skipped when absent) ──────────────────
    if _has("bomb_hits"):
        binary["bomb_hits_HIGH"]  = pd.to_numeric(df["bomb_hits"],    errors="coerce").fillna(0) >= 3
    if _has("impulse_events"):
        binary["impulse_ev_HIGH"] = pd.to_numeric(df["impulse_events"],errors="coerce").fillna(0) >= 2
    if _has("accuracy_pct"):
        binary["accuracy_LOW"]    = pd.to_numeric(df["accuracy_pct"], errors="coerce").fillna(0) < 50.0
    if _has("coins"):
        binary["coins_LOW"]       = pd.to_numeric(df["coins"],        errors="coerce").fillna(0) < 10

    # ── Categorical attention level ────────────────────────────────────────────
    if _has("attention_level"):
        binary["deficit_MODERATE"] = df["attention_level"] == "Moderate Deficit"
        binary["deficit_HIGH"]     = df["attention_level"] == "High Deficit"

    # Build DataFrame; cast every column to bool explicitly
    binary_df = pd.DataFrame(binary, index=df.index).astype(bool)
    return binary_df


# ── FUNCTION 3: run_apriori ────────────────────────────────────────────────────

def run_apriori(
    binary_df: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Run the Apriori algorithm on the binary feature matrix and extract
    association rules that pass the configured support, confidence, and lift
    thresholds.

    Returns:
        frequent_itemsets  — DataFrame of frequent itemsets with support values.
        rules              — DataFrame of filtered, sorted association rules.
    """
    empty_itemsets = pd.DataFrame(columns=["support", "itemsets"])
    empty_rules    = pd.DataFrame()

    if len(binary_df) < 2:
        print("Warning: fewer than 2 rows — Apriori requires multiple records.")
        return empty_itemsets, empty_rules

    frequent_itemsets = apriori(
        binary_df,
        min_support=MIN_SUPPORT,
        use_colnames=True
    )

    if frequent_itemsets.empty:
        print("No frequent itemsets found. Try lowering MIN_SUPPORT.")
        return empty_itemsets, empty_rules

    rules = association_rules(
        frequent_itemsets,
        metric="confidence",
        min_threshold=MIN_CONFIDENCE
    )

    # Filter by minimum lift
    rules = rules[rules["lift"] >= MIN_LIFT]

    # Sort by confidence descending, then lift descending
    rules = rules.sort_values(
        ["confidence", "lift"],
        ascending=[False, False]
    ).reset_index(drop=True)

    return frequent_itemsets, rules


# ── FUNCTION 4: format_rules ───────────────────────────────────────────────────

def format_rules(rules_df: pd.DataFrame) -> list[dict]:
    """
    Convert each row of the mlxtend rules DataFrame into a plain JSON-
    serialisable dict with human-readable fields.

    Returns an empty list if rules_df is empty.
    """
    if rules_df.empty:
        return []

    formatted = []

    for _, row in rules_df.iterrows():
        antecedents = sorted(list(row["antecedents"]))
        consequents = sorted(list(row["consequents"]))

        rule_text = (
            "IF "
            + " AND ".join(antecedents)
            + " THEN "
            + " AND ".join(consequents)
        )

        formatted.append({
            "if_conditions": antecedents,
            "then_outcomes": consequents,
            "support":       round(float(row["support"]),    4),
            "confidence":    round(float(row["confidence"]), 4),
            "lift":          round(float(row["lift"]),       4),
            "rule_text":     rule_text,
        })

    return formatted


# ── FUNCTION 5: save_results ───────────────────────────────────────────────────

def save_results(
    frequent_itemsets: pd.DataFrame,
    rules_df:          pd.DataFrame,
    formatted_rules:   list[dict],
) -> None:
    """
    Persist the mining results (metadata + all rules) to a JSON file.
    """
    output = {
        "generated_at":            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "min_support":             MIN_SUPPORT,
        "min_confidence":          MIN_CONFIDENCE,
        "min_lift":                MIN_LIFT,
        "frequent_itemsets_count": int(len(frequent_itemsets)),
        "rules_count":             int(len(rules_df)),
        "rules":                   formatted_rules,
    }

    os.makedirs(os.path.dirname(OUTPUT_PATH) or ".", exist_ok=True)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)

    print(f"Mining complete. {len(formatted_rules)} rules saved to {OUTPUT_PATH}")


# ── FUNCTION 6: run_mining ─────────────────────────────────────────────────────

def run_mining() -> list[dict]:
    """
    Full pattern-discovery pipeline:
      load → binarize → apriori → format → save → print.

    Returns the list of formatted rule dicts.
    """
    df = load_features()

    binary_df = binarize_features(df)
    print(f"Binary features shape: {binary_df.shape}")

    frequent_itemsets, rules_df = run_apriori(binary_df)
    print(f"Frequent itemsets: {len(frequent_itemsets)}")
    print(f"Association rules: {len(rules_df)}")

    formatted_rules = format_rules(rules_df)

    save_results(frequent_itemsets, rules_df, formatted_rules)

    if formatted_rules:
        print("\nDiscovered rules:")
        for rule in formatted_rules:
            print(f"  [{rule['confidence']:.2f} conf | {rule['lift']:.2f} lift]  {rule['rule_text']}")
    else:
        print("No rules met the confidence/lift thresholds.")

    return formatted_rules


# ── MAIN BLOCK ─────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    rules = run_mining()
