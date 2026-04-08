import pandas as pd
import json
import os
from datetime import datetime

# ── CONSTANTS ──────────────────────────────────────────────────────────────────

FEATURES_PATH = "data/processed_features.csv"
MINING_PATH   = "data/mining_results.json"
OUTPUT_PATH   = "data/cbt_plans.json"

# ── CBT INTERVENTION LIBRARY ───────────────────────────────────────────────────

CBT_LIBRARY = {
    "attention_LOW": {
        "technique": "Mindful Breathing",
        "description": "A breathing exercise to anchor attention and reduce mind-wandering.",
        "steps": [
            "Sit comfortably with both feet flat on the floor.",
            "Inhale slowly for 4 counts, hold for 4 counts, exhale for 6 counts.",
            "If your mind wanders, gently bring focus back to the breath.",
            "End with 3 normal breaths and notice how you feel."
        ],
        "frequency": "Once every morning and before each study session.",
        "duration": "5 minutes"
    },
    "impulse_LOW": {
        "technique": "Stop-Think-Act",
        "description": "A self-regulation technique to pause before responding impulsively.",
        "steps": [
            "When you feel the urge to speak or act immediately, say STOP internally.",
            "Count silently to 3 while taking one slow breath.",
            "Ask yourself: Is this the right moment to respond?",
            "Then act or speak deliberately."
        ],
        "frequency": "Practise 10 times daily in low-stakes situations.",
        "duration": "30 seconds per instance"
    },
    "working_mem_LOW": {
        "technique": "Chunking and Repetition",
        "description": "Breaking information into small groups to improve working memory.",
        "steps": [
            "Split any list or task into groups of 3 items.",
            "Repeat each group aloud twice before moving to the next.",
            "After finishing, try to recall all groups without looking.",
            "Reward yourself for each correct recall."
        ],
        "frequency": "During every study session.",
        "duration": "10 minutes"
    },
    "emotional_LOW": {
        "technique": "Emotion Check-In Journal",
        "description": "Daily mood tracking to build emotional self-awareness.",
        "steps": [
            "Rate your mood on a scale of 1 to 10 each morning and evening.",
            "Write one sentence about what caused that mood.",
            "Identify if the feeling is pleasant, unpleasant, or neutral.",
            "After 7 days, look for patterns in your ratings."
        ],
        "frequency": "Twice daily — morning and evening.",
        "duration": "3 minutes"
    },
    "task_persist_LOW": {
        "technique": "Pomodoro Focus Blocks",
        "description": "Structured work-break cycles to build sustained attention.",
        "steps": [
            "Set a timer for 10 minutes and work on one task only.",
            "When the timer rings, take a 2-minute movement break.",
            "Repeat for 3 to 4 cycles before a longer 10-minute rest.",
            "Gradually increase focus time by 2 minutes each week."
        ],
        "frequency": "During every homework or study session.",
        "duration": "10-minute blocks"
    },
    "fidget_FREQ": {
        "technique": "Sensory Regulation Breaks",
        "description": "Scheduled physical movement to reduce restlessness.",
        "steps": [
            "Every 20 minutes, stand up and do 10 jumping jacks or stretches.",
            "Use a stress ball or fidget tool silently during seated work.",
            "Before starting a task, do 5 slow neck rolls to release tension.",
            "After the break, return to the task immediately."
        ],
        "frequency": "Every 20 minutes during seated work.",
        "duration": "2 minutes"
    },
    "blurt_FREQ": {
        "technique": "Hand-Raise Habit",
        "description": "Training deliberate response initiation to reduce blurting.",
        "steps": [
            "Before speaking in class, place your hand flat on the desk.",
            "Count to 2 silently, then raise your hand if you still want to speak.",
            "At home, practise answering questions only after a 2-second pause.",
            "Celebrate each time you wait — reward the pause, not just the answer."
        ],
        "frequency": "In every classroom and group interaction.",
        "duration": "Ongoing habit"
    },
    "organize_DIFF": {
        "technique": "Task Decomposition",
        "description": "Breaking large tasks into small, visible steps to reduce overwhelm.",
        "steps": [
            "Write down the task at the top of a page.",
            "List every sub-step needed to complete it (aim for 3 to 5 steps).",
            "Do only step 1. Cross it off before reading step 2.",
            "After finishing, review the full list and celebrate completion."
        ],
        "frequency": "For every homework assignment or chore.",
        "duration": "5 minutes to plan"
    },
    "memory_POOR": {
        "technique": "Spaced Repetition Review",
        "description": "Revisiting material at increasing intervals to strengthen memory.",
        "steps": [
            "After learning something new, review it after 1 hour.",
            "Review again after 1 day, then after 3 days, then after 1 week.",
            "Use flashcards or self-quizzing rather than re-reading.",
            "Track which items you recalled correctly and which need more review."
        ],
        "frequency": "At spaced intervals: 1 hour, 1 day, 3 days, 1 week.",
        "duration": "5 to 10 minutes per review"
    },
    "impulse_ev_HIGH": {
        "technique": "Impulse Delay Training",
        "description": "Building a physical pause habit to reduce game and classroom impulsivity.",
        "steps": [
            "When playing games, pause for 1 second before every action.",
            "If you feel like rushing, take one slow breath first.",
            "After each session, count how many times you paused before acting.",
            "Set a target: increase deliberate pauses by 2 each day."
        ],
        "frequency": "During every game session and high-stimulation activity.",
        "duration": "Ongoing habit"
    },
    "deficit_HIGH": {
        "technique": "Cognitive Restructuring",
        "description": "Identifying and replacing unhelpful thought patterns with balanced ones.",
        "steps": [
            "When you feel frustrated, write down the thought causing it.",
            "Ask: Is this thought 100% true? What evidence supports or refutes it?",
            "Write a balanced, realistic version of the thought.",
            "Read the balanced thought aloud and notice the shift in feeling."
        ],
        "frequency": "Whenever a frustrating thought arises. Aim for once daily.",
        "duration": "5 minutes"
    },
}

# Priority order for intervention selection (most important first)
INTERVENTION_PRIORITY = [
    "deficit_HIGH",
    "attention_LOW",
    "impulse_LOW",
    "impulse_ev_HIGH",
    "working_mem_LOW",
    "task_persist_LOW",
    "emotional_LOW",
    "fidget_FREQ",
    "blurt_FREQ",
    "organize_DIFF",
    "memory_POOR",
]

# Weekly schedule category assignments
_DAILY_TECHNIQUES     = {"Mindful Breathing", "Emotion Check-In Journal"}
_FOCUS_TECHNIQUES     = {"Pomodoro Focus Blocks", "Chunking and Repetition"}
_HABIT_TECHNIQUES     = {"Hand-Raise Habit", "Sensory Regulation Breaks"}
_REVIEW_TECHNIQUES    = {"Spaced Repetition Review"}
_RESTRUCTURE_TECHNIQUES = {"Cognitive Restructuring", "Impulse Delay Training", "Stop-Think-Act"}

# Day → technique categories active on that day
_DAY_CATEGORIES = {
    "Mon": (_DAILY_TECHNIQUES, _FOCUS_TECHNIQUES),
    "Tue": (_DAILY_TECHNIQUES, _HABIT_TECHNIQUES),
    "Wed": (_DAILY_TECHNIQUES, _FOCUS_TECHNIQUES, _REVIEW_TECHNIQUES),
    "Thu": (_DAILY_TECHNIQUES, _HABIT_TECHNIQUES, _RESTRUCTURE_TECHNIQUES),
    "Fri": (_DAILY_TECHNIQUES, _FOCUS_TECHNIQUES),
    "Sat": (_REVIEW_TECHNIQUES,),
    "Sun": (_RESTRUCTURE_TECHNIQUES,),
}

# ── FUNCTION 1: load_inputs ────────────────────────────────────────────────────

def load_inputs() -> tuple[pd.DataFrame, dict]:
    """
    Load the processed feature matrix and the mining results.
    Raises FileNotFoundError with a clear message if either file is missing.
    """
    if not os.path.exists(FEATURES_PATH):
        raise FileNotFoundError(
            f"Processed features not found at '{FEATURES_PATH}'. "
            "Run preprocess.py first."
        )
    if not os.path.exists(MINING_PATH):
        raise FileNotFoundError(
            f"Mining results not found at '{MINING_PATH}'. "
            "Run mining.py first."
        )

    features_df = pd.read_csv(FEATURES_PATH)

    with open(MINING_PATH, "r", encoding="utf-8") as f:
        mining_data = json.load(f)

    return features_df, mining_data


# ── FUNCTION 2: get_triggered_conditions ──────────────────────────────────────

def get_triggered_conditions(student_row: pd.Series) -> list[str]:
    """
    Evaluate each binary condition against the student's feature values.
    Only conditions whose source column exists and is non-null are included.
    Returns a list of triggered condition key strings.
    """
    triggered = []

    def _val(col):
        """Return the column value if it exists and is not NaN, else None."""
        if col in student_row.index and pd.notna(student_row[col]):
            return student_row[col]
        return None

    # Slider-based conditions
    v = _val("attention_n")
    if v is not None and float(v) < 0.5:
        triggered.append("attention_LOW")

    v = _val("impulse_n")
    if v is not None and float(v) < 0.5:
        triggered.append("impulse_LOW")

    v = _val("working_mem_n")
    if v is not None and float(v) < 0.5:
        triggered.append("working_mem_LOW")

    v = _val("emotional_n")
    if v is not None and float(v) < 0.5:
        triggered.append("emotional_LOW")

    v = _val("task_persist_n")
    if v is not None and float(v) < 0.5:
        triggered.append("task_persist_LOW")

    # Behaviour-based conditions
    v = _val("fidget_n")
    if v is not None and float(v) >= 2:
        triggered.append("fidget_FREQ")

    v = _val("blurt_n")
    if v is not None and float(v) >= 2:
        triggered.append("blurt_FREQ")

    v = _val("organize_n")
    if v is not None and float(v) >= 2:
        triggered.append("organize_DIFF")

    v = _val("memory_obs_n")
    if v is not None and float(v) >= 2:
        triggered.append("memory_POOR")

    # Game-based condition (optional column)
    v = _val("impulse_events")
    if v is not None and float(v) >= 2:
        triggered.append("impulse_ev_HIGH")

    # Categorical condition
    v = _val("attention_level")
    if v is not None and str(v) == "High Deficit":
        triggered.append("deficit_HIGH")

    return triggered


# ── FUNCTION 3: build_plan ────────────────────────────────────────────────────

def build_plan(
    student_row:          pd.Series,
    triggered_conditions: list[str],
    rules:                list[dict],
) -> dict:
    """
    Construct a full personalised CBT plan for one student by combining:
    - triggered conditions → mapped interventions (max 5, priority ordered)
    - mining rules whose antecedents overlap with triggered conditions
    - a weekly schedule distributing techniques across Mon–Sun
    - an encouragement message tailored to the student's attention level
    """

    def _safe_get(col, default="N/A"):
        if col in student_row.index and pd.notna(student_row[col]):
            return student_row[col]
        return default

    student_name    = _safe_get("name", "Unknown")
    attention_level = str(_safe_get("attention_level", "N/A"))
    deficit_score   = _safe_get("attention_deficit_score", None)

    # ── Relevant rules ────────────────────────────────────────────────────────
    triggered_set = set(triggered_conditions)
    matching_rules = [
        rule for rule in rules
        if any(cond in triggered_set for cond in rule.get("if_conditions", []))
    ]
    # Sort by confidence descending; take top 5
    matching_rules_sorted = sorted(
        matching_rules,
        key=lambda r: r.get("confidence", 0),
        reverse=True
    )[:5]
    relevant_rule_texts = [r["rule_text"] for r in matching_rules_sorted]

    # ── Interventions (max 5, priority ordered) ────────────────────────────────
    prioritised = [
        key for key in INTERVENTION_PRIORITY
        if key in triggered_set and key in CBT_LIBRARY
    ][:5]

    interventions = []
    for key in prioritised:
        entry = dict(CBT_LIBRARY[key])
        entry["condition_key"] = key
        interventions.append(entry)

    # ── Weekly schedule ────────────────────────────────────────────────────────
    student_techniques = {iv["technique"] for iv in interventions}

    weekly_schedule: dict[str, list[str]] = {}
    for day, category_sets in _DAY_CATEGORIES.items():
        scheduled_today = []
        for category_set in category_sets:
            for technique in sorted(category_set):   # sort for determinism
                if technique in student_techniques:
                    scheduled_today.append(technique)
        weekly_schedule[day] = scheduled_today

    # ── Encouragement message ─────────────────────────────────────────────────
    encouragement_map = {
        "High Deficit": (
            "Every small step you take is building a stronger, more focused "
            "mind. You are braver than you believe and more capable than "
            "you know. Keep going — your effort matters!"
        ),
        "Moderate Deficit": (
            "You are making great progress! With consistent practice, your "
            "focus and confidence will keep growing. Believe in yourself "
            "— you have got this!"
        ),
        "Low Risk": (
            "You are doing wonderfully! Keep up your great habits and "
            "challenge yourself a little more each day. The sky is the "
            "limit for you!"
        ),
    }
    encouragement = encouragement_map.get(
        attention_level,
        encouragement_map["Low Risk"]
    )

    return {
        "student_name":          str(student_name),
        "age":                   _safe_get("age"),
        "grade":                 _safe_get("grade"),
        "subject":               _safe_get("subject"),
        "generated_at":          datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "attention_level":       attention_level,
        "deficit_score":         round(float(deficit_score), 4) if deficit_score is not None else None,
        "triggered_conditions":  triggered_conditions,
        "relevant_rules":        relevant_rule_texts,
        "interventions":         interventions,
        "weekly_schedule":       weekly_schedule,
        "encouragement":         encouragement,
    }


# ── FUNCTION 4: run_cbt_engine ────────────────────────────────────────────────

def run_cbt_engine() -> list[dict]:
    """
    Full CBT personalisation pipeline:
      load → for each student: get conditions → build plan
      → save all plans → print summary.
    Returns the list of plan dicts.
    """
    features_df, mining_data = load_inputs()
    rules = mining_data.get("rules", [])

    plans = []
    for _, row in features_df.iterrows():
        triggered = get_triggered_conditions(row)
        plan      = build_plan(row, triggered, rules)
        plans.append(plan)

        print(
            f"Student: {plan['student_name']} | "
            f"Level: {plan['attention_level']} | "
            f"Interventions: {len(plan['interventions'])} | "
            f"Rules matched: {len(plan['relevant_rules'])}"
        )

    os.makedirs(os.path.dirname(OUTPUT_PATH) or ".", exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(plans, f, indent=2, default=str)

    print(f"CBT plans saved to {OUTPUT_PATH}")
    return plans


# ── MAIN BLOCK ─────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    plans = run_cbt_engine()
