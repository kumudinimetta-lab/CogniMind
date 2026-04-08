import streamlit as st
import pandas as pd
import os
from datetime import datetime

# ── PAGE CONFIG ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CogniMind — Student Assessment",
    layout="centered"
)

st.title("🧠 CogniMind")
st.markdown("#### Module 110 — Questionnaire")
st.divider()

# ── SECTION 1: STUDENT INFORMATION ────────────────────────────────────────────
st.subheader("📋 Section 1 — Student Information")

student_name = st.text_input("Student Name")

age = st.selectbox("Age", options=["— Select —"] + list(range(8, 14)))

grade = st.selectbox(
    "Grade / Class",
    options=["Class 3", "Class 4", "Class 5", "Class 6", "Class 7", "Class 8"]
)

favourite_subject = st.selectbox(
    "Favourite Subject",
    options=["Mathematics", "Science", "English", "Social Studies", "Telugu"]
)

gender = st.selectbox(
    "Gender",
    options=["Male", "Female", "Prefer not to say"]
)

st.divider()

# ── SECTION 2: COGNITIVE PARAMETER RATINGS ────────────────────────────────────
st.subheader("🧩 Section 2 — Cognitive Parameter Ratings")
st.caption("Rate each parameter from 1 (lowest) to 10 (highest).")

col1, col2 = st.columns(2)

with col1:
    attention_stability   = st.slider("Attention Stability",   1, 10, 5)
    impulse_control       = st.slider("Impulse Control",       1, 10, 5)
    working_memory        = st.slider("Working Memory",        1, 10, 5)
    emotional_balance     = st.slider("Emotional Balance",     1, 10, 5)

with col2:
    reasoning_ability     = st.slider("Reasoning Ability",    1, 10, 5)
    task_persistence      = st.slider("Task Persistence",     1, 10, 5)
    iq_indicator          = st.slider("IQ Indicator",         1, 10, 5)
    eq_indicator          = st.slider("EQ Indicator",         1, 10, 5)

st.divider()

# ── SECTION 3: BEHAVIORAL OBSERVATIONS ────────────────────────────────────────
st.subheader("🔍 Section 3 — Behavioral Observations")
st.caption("Select the frequency that best describes the student's behaviour.")

frequency_options = ["Never", "Rarely", "Sometimes", "Often", "Always"]

bcol1, bcol2 = st.columns(2)

with bcol1:
    fidgets = st.selectbox(
        "Does the student fidget or tap hands/feet?",
        options=frequency_options
    )
    blurts_answers = st.selectbox(
        "Does the student blurt answers before the question ends?",
        options=frequency_options
    )
    difficulty_organizing = st.selectbox(
        "Does the student have difficulty organizing tasks?",
        options=frequency_options
    )

with bcol2:
    low_daily_memory = st.selectbox(
        "Does the student have low memory in daily activities?",
        options=frequency_options
    )
    emotional_hyperactivity = st.selectbox(
        "Does the student show emotional hyperactivity?",
        options=frequency_options
    )
    spontaneous_answers = st.selectbox(
        "Does the student spontaneously utter answers?",
        options=frequency_options
    )

st.divider()

# ── SUBMIT BUTTON ──────────────────────────────────────────────────────────────
if st.button("💾 Save Profile & Proceed", use_container_width=True):
    missing_fields = []

    if not student_name.strip():
        missing_fields.append("Student Name")
    if age == "— Select —":
        missing_fields.append("Age")

    if missing_fields:
        st.error(f"Please fill in the following required fields: {', '.join(missing_fields)}")
    else:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        record = {
            "timestamp":    timestamp,
            "name":         student_name.strip(),
            "age":          age,
            "grade":        grade,
            "subject":      favourite_subject,
            "gender":       gender,
            "attention":    attention_stability,
            "impulse":      impulse_control,
            "working_mem":  working_memory,
            "emotional":    emotional_balance,
            "reasoning":    reasoning_ability,
            "task_persist": task_persistence,
            "iq":           iq_indicator,
            "eq":           eq_indicator,
            "fidget":       fidgets,
            "blurt":        blurts_answers,
            "organize":     difficulty_organizing,
            "memory_obs":   low_daily_memory,
            "emotion_hyper":emotional_hyperactivity,
            "spontaneous":  spontaneous_answers,
        }

        df_row = pd.DataFrame([record])

        csv_path = os.path.join("data", "survey_responses.csv")

        if os.path.exists(csv_path):
            df_row.to_csv(csv_path, mode="a", header=False, index=False)
        else:
            os.makedirs("data", exist_ok=True)
            df_row.to_csv(csv_path, mode="w", header=True, index=False)

        st.success(f"✅ Profile saved for {student_name.strip()}!")
        st.dataframe(df_row, use_container_width=True)

# ── SIDEBAR — LIVE SESSION SUMMARY ────────────────────────────────────────────
with st.sidebar:
    st.header("📊 Session Summary")
    st.caption("Updates live as you adjust the sliders.")

    st.markdown("**Student**")
    st.write(student_name if student_name.strip() else "_Not entered yet_")

    st.divider()

    st.markdown("**Cognitive Parameters**")

    cognitive_params = {
        "Attention Stability":  attention_stability,
        "Impulse Control":      impulse_control,
        "Working Memory":       working_memory,
        "Emotional Balance":    emotional_balance,
        "Reasoning Ability":    reasoning_ability,
        "Task Persistence":     task_persistence,
        "IQ Indicator":         iq_indicator,
        "EQ Indicator":         eq_indicator,
    }

    for param_name, param_value in cognitive_params.items():
        st.metric(label=param_name, value=f"{param_value} / 10")
