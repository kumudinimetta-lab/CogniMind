import streamlit as st
import pandas as pd
import numpy as np
import json
import os
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
from datetime import datetime

# ── CONSTANTS ──────────────────────────────────────────────────────────────────

FEATURES_PATH = "data/processed_features.csv"
PLANS_PATH    = "data/cbt_plans.json"
MINING_PATH   = "data/mining_results.json"

SLIDER_COLS = [
    "attention", "impulse", "working_mem", "emotional",
    "reasoning", "task_persist", "iq", "eq"
]

SLIDER_LABELS = {
    "attention":    "Attention Stability",
    "impulse":      "Impulse Control",
    "working_mem":  "Working Memory",
    "emotional":    "Emotional Balance",
    "reasoning":    "Reasoning Ability",
    "task_persist": "Task Persistence",
    "iq":           "IQ Indicator",
    "eq":           "EQ Indicator"
}

LEVEL_COLORS = {
    "High Deficit":     "#ef4444",
    "Moderate Deficit": "#f59e0b",
    "Low Risk":         "#22c55e"
}

# ── PAGE CONFIG ────────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="CogniMind Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inject subtle custom CSS for a polished look
st.markdown("""
<style>
    .block-container { padding-top: 1.5rem; }
    h1 { color: #6366f1; }
    h2 { color: #4f46e5; }
    .stMetric label { font-size: 0.85rem; color: #64748b; }
    .badge-green  { background:#22c55e22; color:#15803d;
                    padding:2px 8px; border-radius:12px;
                    font-weight:600; font-size:0.8rem; }
    .badge-amber  { background:#f59e0b22; color:#b45309;
                    padding:2px 8px; border-radius:12px;
                    font-weight:600; font-size:0.8rem; }
    .rule-row     { border-bottom:1px solid #e2e8f0;
                    padding:6px 0; font-size:0.9rem; }
</style>
""", unsafe_allow_html=True)


# ── FUNCTION 1: load_data ──────────────────────────────────────────────────────

def load_data():
    """
    Load all three data files. Returns None for any file that does not exist.
    Returns (features_df, plans_list, mining_data).
    """
    features_df  = None
    plans_list   = None
    mining_data  = None

    if os.path.exists(FEATURES_PATH):
        features_df = pd.read_csv(FEATURES_PATH)

    if os.path.exists(PLANS_PATH):
        with open(PLANS_PATH, "r", encoding="utf-8") as f:
            plans_list = json.load(f)

    if os.path.exists(MINING_PATH):
        with open(MINING_PATH, "r", encoding="utf-8") as f:
            mining_data = json.load(f)

    return features_df, plans_list, mining_data


# ── FUNCTION 2: render_sidebar ────────────────────────────────────────────────

def render_sidebar(features_df: pd.DataFrame, plans_list: list) -> str:
    """
    Render the sidebar with branding, student selector, and session info.
    Returns the selected student name.
    """
    with st.sidebar:
        st.markdown("## 🧠 CogniMind")
        st.caption("Attention Monitoring System")
        st.divider()

        student_names = sorted(features_df["name"].dropna().unique().tolist())
        selected = st.selectbox("Select Student", options=student_names)

        st.divider()
        st.markdown("### 📊 Session Info")

        col1, col2 = st.columns(2)
        with col1:
            st.metric("Students", len(student_names))
        with col2:
            st.metric("CBT Plans", len(plans_list) if plans_list else 0)

        if "timestamp" in features_df.columns:
            try:
                last_ts = pd.to_datetime(
                    features_df["timestamp"], errors="coerce"
                ).max()
                st.caption(f"Last updated: {last_ts.strftime('%Y-%m-%d %H:%M')}")
            except Exception:
                pass

        st.divider()
        st.caption("CogniMind v1.0 — Module 160")

    return selected


# ── FUNCTION 3: render_overview_metrics ───────────────────────────────────────

def render_overview_metrics(student_row: pd.Series, plan: dict) -> None:
    """
    Display 4 metric cards and an attention-level alert box.
    """
    c1, c2, c3, c4 = st.columns(4)

    def _safe(col, default=5):
        if col in student_row.index and pd.notna(student_row[col]):
            return float(student_row[col])
        return float(default)

    attention    = _safe("attention")
    impulse      = _safe("impulse")
    working_mem  = _safe("working_mem")
    deficit      = plan.get("deficit_score", 0.0) or 0.0

    with c1:
        st.metric(
            "Attention Score",
            f"{attention:.0f}/10",
            delta=f"{attention - 5:+.0f} vs baseline"
        )
    with c2:
        st.metric(
            "Impulse Control",
            f"{impulse:.0f}/10",
            delta=f"{impulse - 5:+.0f} vs baseline"
        )
    with c3:
        st.metric(
            "Working Memory",
            f"{working_mem:.0f}/10",
            delta=f"{working_mem - 5:+.0f} vs baseline"
        )
    with c4:
        delta_label = "↑ higher = more deficit"
        st.metric(
            "Deficit Score",
            f"{deficit:.2f}",
            delta=delta_label,
            delta_color="inverse"
        )

    level      = plan.get("attention_level", "N/A")
    n_interv   = len(plan.get("interventions", []))
    alert_text = f"Attention Level: **{level}** — {n_interv} intervention(s) recommended."

    if level == "Low Risk":
        st.success(alert_text)
    elif level == "Moderate Deficit":
        st.warning(alert_text)
    else:
        st.error(alert_text)


# ── FUNCTION 4: render_cognitive_bar_chart ────────────────────────────────────

def render_cognitive_bar_chart(student_row: pd.Series):
    """
    Horizontal bar chart of all 8 raw slider values (1–10),
    color-coded green / amber / red by performance band.
    Returns a matplotlib Figure.
    """
    labels = []
    values = []
    colors = []

    for col in reversed(SLIDER_COLS):
        if col in student_row.index and pd.notna(student_row[col]):
            val = float(student_row[col])
        else:
            val = 5.0
        labels.append(SLIDER_LABELS.get(col, col))
        values.append(val)
        if val >= 7:
            colors.append("#22c55e")
        elif val >= 5:
            colors.append("#f59e0b")
        else:
            colors.append("#ef4444")

    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.barh(labels, values, color=colors, edgecolor="white", height=0.6)

    ax.axvline(x=5, color="#94a3b8", linestyle="--", linewidth=1.2, label="Baseline (5)")
    ax.set_xlim(0, 10)
    ax.set_xlabel("Score (1–10)", fontsize=10)
    ax.set_title("Cognitive Parameter Breakdown", fontsize=13, fontweight="bold", pad=12)
    ax.legend(loc="lower right", fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(axis="y", labelsize=10)

    # Value labels inside bars
    for bar, val in zip(bars, values):
        ax.text(
            min(val + 0.15, 9.5),
            bar.get_y() + bar.get_height() / 2,
            f"{val:.0f}",
            va="center", ha="left", fontsize=9, color="#1e293b"
        )

    patches = [
        mpatches.Patch(color="#22c55e", label="Strong (≥7)"),
        mpatches.Patch(color="#f59e0b", label="Moderate (5–6)"),
        mpatches.Patch(color="#ef4444", label="Needs Support (<5)"),
    ]
    ax.legend(handles=patches, loc="lower right", fontsize=8)

    fig.tight_layout()
    return fig


# ── FUNCTION 5: render_game_metrics ───────────────────────────────────────────

def render_game_metrics(student_row: pd.Series):
    """
    Show game session metrics if data is available.
    Returns a matplotlib Figure for the correct/wrong bar, or None.
    """
    if "score" not in student_row.index or pd.isna(student_row.get("score")):
        st.info("🎮 Game assessment not yet completed.")
        return None

    def _g(col, default=0):
        if col in student_row.index and pd.notna(student_row[col]):
            return student_row[col]
        return default

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("🏆 Game Score", int(_g("score")))
    with c2:
        st.metric("🪙 Coins", int(_g("coins")))
    with c3:
        acc = float(_g("accuracy_pct", 0))
        st.metric("🎯 Accuracy", f"{acc:.1f}%")
    with c4:
        st.metric("⚡ Impulse Events", int(_g("impulse_events")))

    correct = int(_g("correct_answers"))
    wrong   = int(_g("wrong_answers"))
    total   = correct + wrong

    if total == 0:
        return None

    fig, ax = plt.subplots(figsize=(8, 1.4))
    ax.barh([0], [correct],          color="#22c55e", height=0.5, label="Correct")
    ax.barh([0], [wrong], left=correct, color="#ef4444", height=0.5, label="Wrong")
    ax.set_xlim(0, total)
    ax.set_yticks([])
    ax.set_xlabel("Answers", fontsize=9)
    ax.set_title("Quiz Performance", fontsize=10, fontweight="bold")
    ax.legend(loc="lower right", fontsize=8)
    ax.spines[["top", "right", "left"]].set_visible(False)
    fig.tight_layout()
    return fig


# ── FUNCTION 6: render_cbt_plan ───────────────────────────────────────────────

def render_cbt_plan(plan: dict) -> None:
    """
    Render the full personalised CBT intervention plan for one student.
    """
    st.markdown("## 🧩 Personalised CBT Intervention Plan")

    # Triggered conditions
    st.markdown("### Triggered Conditions")
    conditions = plan.get("triggered_conditions", [])
    st.code("  |  ".join(conditions) if conditions else "No conditions triggered.", language=None)

    # Relevant rules
    relevant_rules = plan.get("relevant_rules", [])
    st.markdown("### Matched Association Rules")
    if relevant_rules:
        for rule_text in relevant_rules:
            st.markdown(f"- {rule_text}")
    else:
        st.caption("No matching rules from mining results.")

    st.divider()

    # Interventions
    st.markdown("### Recommended Interventions")
    interventions = plan.get("interventions", [])
    if not interventions:
        st.info("No interventions assigned for this student.")
    else:
        for iv in interventions:
            with st.expander(f"🔹 {iv['technique']}", expanded=False):
                st.markdown(f"*{iv['description']}*")
                st.markdown("**Steps:**")
                for idx, step in enumerate(iv["steps"], 1):
                    st.markdown(f"{idx}. {step}")
                fc1, fc2 = st.columns(2)
                with fc1:
                    st.metric("Frequency", iv["frequency"])
                with fc2:
                    st.metric("Duration", iv["duration"])

    st.divider()

    # Weekly schedule
    st.markdown("### 📅 Weekly Practice Schedule")
    schedule = plan.get("weekly_schedule", {})
    day_order = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    sched_rows = []
    for day in day_order:
        techniques = schedule.get(day, [])
        sched_rows.append({
            "Day": day,
            "Scheduled Techniques": ", ".join(techniques) if techniques else "Rest"
        })
    st.dataframe(
        pd.DataFrame(sched_rows).set_index("Day"),
        use_container_width=True
    )

    st.divider()

    # Encouragement
    encouragement = plan.get("encouragement", "")
    st.info(f"💬 **Encouragement:** {encouragement}")


# ── FUNCTION 7: render_association_rules ──────────────────────────────────────

def render_association_rules(mining_data: dict) -> None:
    """
    Display discovered association rules from Module 140.
    """
    st.markdown("## 🔗 Association Rules Discovered (Module 140)")

    if mining_data is None:
        st.info("Mining results not found. Run mining.py first.")
        return

    rules = mining_data.get("rules", [])

    # Summary metrics
    m1, m2, m3 = st.columns(3)
    with m1:
        st.metric("Total Rules", mining_data.get("rules_count", 0))
    with m2:
        st.metric("Min Support", mining_data.get("min_support", "—"))
    with m3:
        st.metric("Min Confidence", mining_data.get("min_confidence", "—"))

    if not rules:
        st.info("No association rules found. Try collecting more student data.")
        return

    st.markdown("### Top Rules")
    for rule in rules[:10]:
        conf  = rule.get("confidence", 0)
        lift  = rule.get("lift", 0)
        text  = rule.get("rule_text", "")
        badge_class = "badge-green" if conf >= 0.85 else "badge-amber"
        st.markdown(
            f'<div class="rule-row">'
            f'{text} &nbsp;&nbsp;'
            f'<span class="{badge_class}">conf {conf:.2f}</span> &nbsp;'
            f'<span class="badge-amber">lift {lift:.2f}</span>'
            f'</div>',
            unsafe_allow_html=True
        )

    st.divider()
    st.markdown("### All Rules (Table View)")
    if rules:
        rules_df = pd.DataFrame([
            {
                "if_conditions":  ", ".join(r.get("if_conditions", [])),
                "then_outcomes":  ", ".join(r.get("then_outcomes", [])),
                "support":        r.get("support"),
                "confidence":     r.get("confidence"),
                "lift":           r.get("lift"),
            }
            for r in rules
        ])
        st.dataframe(rules_df, use_container_width=True)


# ── FUNCTION 8: render_population_chart ───────────────────────────────────────

def render_population_chart(features_df: pd.DataFrame) -> None:
    """
    Class-level overview: attention level pie chart + deficit vs impulse scatter.
    Only renders when more than 1 student is present.
    """
    st.markdown("## 🏫 Class Overview")

    if len(features_df) <= 1:
        st.info("Class overview requires data from more than one student.")
        return

    pc1, pc2 = st.columns(2)

    # ── Pie chart ─────────────────────────────────────────────────────────────
    with pc1:
        level_counts = features_df["attention_level"].value_counts()
        labels       = level_counts.index.tolist()
        sizes        = level_counts.values.tolist()
        pie_colors   = [LEVEL_COLORS.get(l, "#94a3b8") for l in labels]

        fig_pie, ax_pie = plt.subplots(figsize=(5, 5))
        ax_pie.pie(
            sizes,
            labels=labels,
            colors=pie_colors,
            autopct="%1.0f%%",
            startangle=140,
            wedgeprops={"edgecolor": "white", "linewidth": 1.5}
        )
        ax_pie.set_title("Attention Level Distribution", fontsize=12, fontweight="bold")
        fig_pie.tight_layout()
        st.pyplot(fig_pie)
        plt.close(fig_pie)

    # ── Scatter plot ──────────────────────────────────────────────────────────
    with pc2:
        fig_sc, ax_sc = plt.subplots(figsize=(6, 5))

        for level, color in LEVEL_COLORS.items():
            subset = features_df[features_df["attention_level"] == level]
            if subset.empty:
                continue
            x = pd.to_numeric(subset["attention_deficit_score"], errors="coerce")
            y = pd.to_numeric(subset.get("impulse_n", pd.Series([0.5]*len(subset))), errors="coerce")
            ax_sc.scatter(x, y, color=color, label=level, s=90, edgecolors="white", linewidths=0.8)
            for _, row in subset.iterrows():
                xv = float(row["attention_deficit_score"]) if pd.notna(row.get("attention_deficit_score")) else 0
                yv = float(row["impulse_n"]) if "impulse_n" in row.index and pd.notna(row.get("impulse_n")) else 0.5
                ax_sc.annotate(
                    str(row["name"]),
                    (xv, yv),
                    textcoords="offset points",
                    xytext=(5, 4),
                    fontsize=7,
                    color="#475569"
                )

        ax_sc.set_xlabel("Attention Deficit Score →", fontsize=10)
        ax_sc.set_ylabel("Impulse Control (normalised) →", fontsize=10)
        ax_sc.set_title("Deficit Score vs Impulse Control", fontsize=12, fontweight="bold")
        ax_sc.legend(fontsize=8)
        ax_sc.spines[["top", "right"]].set_visible(False)
        fig_sc.tight_layout()
        st.pyplot(fig_sc)
        plt.close(fig_sc)


# ── MAIN ──────────────────────────────────────────────────────────────────────

def main() -> None:
    """
    Entry point for the CogniMind dashboard Streamlit app.
    Orchestrates data loading, student selection, and tab rendering.
    """
    features_df, plans_list, mining_data = load_data()

    # ── Guard: features required ───────────────────────────────────────────────
    if features_df is None or features_df.empty:
        st.error(
            "**No processed features found.**\n\n"
            "Please run the following modules first:\n"
            "1. `streamlit run src/survey_app.py` — collect survey responses\n"
            "2. `python src/preprocess.py` — generate processed_features.csv"
        )
        st.stop()

    # ── Guard: CBT plans optional warning ─────────────────────────────────────
    if plans_list is None:
        st.warning(
            "⚠️ CBT plans not found. Run `python src/cbt_engine.py` to generate plans. "
            "The CBT Plan tab will be unavailable until then."
        )

    # ── Sidebar ───────────────────────────────────────────────────────────────
    selected_name = render_sidebar(features_df, plans_list or [])

    # ── Filter to most recent row for selected student ─────────────────────────
    student_df = features_df[features_df["name"] == selected_name].copy()
    if "timestamp" in student_df.columns:
        student_df["timestamp"] = pd.to_datetime(student_df["timestamp"], errors="coerce")
        student_df = student_df.sort_values("timestamp", ascending=False)
    student_row = student_df.iloc[0] if not student_df.empty else features_df.iloc[0]

    # ── Find matching CBT plan ─────────────────────────────────────────────────
    plan = {}
    if plans_list:
        matches = [p for p in plans_list if p.get("student_name") == selected_name]
        plan = matches[0] if matches else {}

    # ── Page header ───────────────────────────────────────────────────────────
    st.markdown(f"# 🧠 CogniMind — {selected_name}")
    st.caption(f"Module 160 — Visual Progress Dashboard  |  "
               f"Generated {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    st.divider()

    # ── Tabs ──────────────────────────────────────────────────────────────────
    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 Overview",
        "🧩 CBT Plan",
        "🔗 Association Rules",
        "🏫 Class Overview"
    ])

    with tab1:
        if plan:
            render_overview_metrics(student_row, plan)
        else:
            st.info("Run cbt_engine.py to populate deficit score and attention level metrics.")
            # Fall back to showing what we have
            if "attention_level" in student_row.index and pd.notna(student_row.get("attention_level")):
                level = str(student_row["attention_level"])
                fallback_plan = {
                    "deficit_score": float(student_row.get("attention_deficit_score", 0) or 0),
                    "attention_level": level,
                    "interventions": []
                }
                render_overview_metrics(student_row, fallback_plan)

        st.divider()
        fig_bar = render_cognitive_bar_chart(student_row)
        st.pyplot(fig_bar)
        plt.close(fig_bar)

        st.divider()
        st.markdown("### 🎮 Game Session Metrics")
        fig_game = render_game_metrics(student_row)
        if fig_game is not None:
            st.pyplot(fig_game)
            plt.close(fig_game)

    with tab2:
        if plan:
            render_cbt_plan(plan)
        else:
            st.warning(
                "No CBT plan found for this student. "
                "Run `python src/cbt_engine.py` to generate plans."
            )

    with tab3:
        render_association_rules(mining_data)

    with tab4:
        render_population_chart(features_df)


if __name__ == "__main__":
    main()
