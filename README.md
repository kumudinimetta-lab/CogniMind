# CogniMind — Intelligent Cognitive Neuroscience System

## Overview

CogniMind is an intelligent cognitive neuroscience system for attention monitoring and personalised behavioural intervention in students aged 8–13. It integrates Cognitive Behavioral Therapy (CBT) principles, a Unity 2D game assessment, Apriori association rule mining, and an adaptive feedback loop to detect attention deficits early and deliver student-specific intervention plans. The system was developed at VNR Vignana Jyothi Institute of Engineering and Technology and is currently under patent protection.

## Patent Information

| Field | Details |
|---|---|
| **Title** | Intelligent Cognitive Neuroscience System for Attention Monitoring and Personalized Behavioral Intervention in Students |
| **Applicant** | VNR Vignana Jyothi Institute of Engineering and Technology (VNR VJIET) |
| **Filed** | February 6, 2026 |

## Tech Stack

| Component | Technology |
|---|---|
| Game (M-120) | Unity + C# |
| Backend | Python 3.10+ |
| Survey (M-110) | Streamlit |
| Preprocessing | pandas, numpy |
| Mining (M-140) | mlxtend (Apriori) |
| Dashboard | Streamlit + matplotlib + seaborn |
| IDE | Google Antigravity |

## Project Structure

```
CogniMind/
├── game/
│   └── Assets/
│       └── Scripts/
│           ├── PlayerController.cs     # 2D movement + jump
│           ├── GameManager.cs          # Session stats + timer
│           ├── QuestionManager.cs      # Quiz panel + reaction time
│           └── DataExporter.cs         # JSON session export
├── data/
│   ├── survey_responses.csv            # Written by M-110
│   ├── game_sessions.json              # Written by Unity
│   ├── processed_features.csv          # Written by M-130
│   ├── mining_results.json             # Written by M-140
│   ├── cbt_plans.json                  # Written by M-150
│   ├── feedback_report.json            # Written by M-170
│   ├── game_difficulty.json            # Written by M-170, read by Unity
│   └── pipeline_log.json               # Written by main.py
├── src/
│   ├── survey_app.py                   # M-110: Streamlit survey form
│   ├── preprocess.py                   # M-130: Data cleaning + normalization
│   ├── mining.py                       # M-140: Apriori pattern discovery
│   ├── cbt_engine.py                   # M-150: CBT intervention generator
│   ├── dashboard.py                    # M-160: Streamlit progress dashboard
│   ├── feedback_loop.py                # M-170: Adaptive difficulty + CBT updater
│   └── main.py                         # Master pipeline runner
├── notebooks/
│   └── eda.ipynb                       # Exploratory data analysis
├── requirements.txt
├── README.md
└── .gitignore
```

## Setup Instructions

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the survey (collect student data)

```bash
streamlit run src/survey_app.py
```

or via the pipeline runner:

```bash
python src/main.py --survey
```

### 3. Run the full Python pipeline

```bash
python src/main.py
```

This runs Modules 130 → 140 → 150 → 170 in sequence and saves a pipeline log to `data/pipeline_log.json`.

### 4. View the dashboard

```bash
streamlit run src/dashboard.py
```

or via the pipeline runner:

```bash
python src/main.py --dashboard
```

### 5. Skip specific steps

```bash
python src/main.py --skip mining feedback
```

Available step names: `preprocessing`, `mining`, `cbt`, `feedback`.

## Module Reference

| Module | File | Description |
|---|---|---|
| M-110 | `src/survey_app.py` | Streamlit survey form — collects cognitive and behavioural ratings from students |
| M-120 | `game/Assets/Scripts/` | Unity C# game scripts — 2D coin-collector measuring attention and impulse control |
| M-130 | `src/preprocess.py` | Data cleaning, normalisation, and feature engineering |
| M-140 | `src/mining.py` | Apriori association rule mining to discover behavioural patterns |
| M-150 | `src/cbt_engine.py` | CBT intervention plan generator — maps patterns to personalised techniques |
| M-160 | `src/dashboard.py` | Streamlit progress dashboard for educators and therapists |
| M-170 | `src/feedback_loop.py` | Adaptive difficulty engine and CBT plan update evaluator |
| — | `src/main.py` | Master pipeline runner with CLI and step-skipping support |

## Data Files

| File | Written by | Read by |
|---|---|---|
| `data/survey_responses.csv` | M-110 | M-130 |
| `data/game_sessions.json` | Unity (M-120) | M-130, M-170 |
| `data/processed_features.csv` | M-130 | M-140, M-150, M-160, M-170 |
| `data/mining_results.json` | M-140 | M-150, M-160 |
| `data/cbt_plans.json` | M-150 | M-160, M-170 |
| `data/feedback_report.json` | M-170 | M-160 |
| `data/game_difficulty.json` | M-170 | Unity (next session) |
| `data/pipeline_log.json` | `main.py` | Developer reference |

## Unity Setup

1. Open the `game/` folder as a Unity 2D project.
2. In **Unity → Preferences → External Tools**, set **External Script Editor** to Google Antigravity.
3. Attach scripts to GameObjects in your scene:
   - `PlayerController.cs` → **Player** GameObject (add Rigidbody2D + GroundCheck child Transform)
   - `GameManager.cs` → empty GameObject named **GameManager**
   - `QuestionManager.cs` → **UI Canvas** GameObject (wire up question panel, Text, and 4 Buttons in Inspector)
   - `DataExporter.cs` → empty GameObject named **DataExporter**
4. Create a **Ground** layer in Unity and assign it to all floor/platform GameObjects.
5. After each game session, copy `game_sessions.json` from `Application.persistentDataPath` to the project `data/` folder.
6. Run `python src/main.py` to process the new session data.

> **Finding persistentDataPath on Windows:**
> `C:\Users\<username>\AppData\LocalLow\<CompanyName>\<ProductName>\game_sessions.json`

## Running the Full System (End-to-End)

```
Step 1 → Student fills the survey
         streamlit run src/survey_app.py
         Writes: data/survey_responses.csv

Step 2 → Student plays the Unity game
         Writes: data/game_sessions.json (via DataExporter.cs)

Step 3 → Run the full Python pipeline
         python src/main.py
         Runs:  M-130 preprocess → M-140 mining →
                M-150 CBT engine → M-170 feedback loop

Step 4 → View results on the dashboard
         streamlit run src/dashboard.py

Step 5 → Unity reads game_difficulty.json at the next
         game session start to automatically adjust difficulty
```

## CBT Intervention Techniques

The system delivers up to 5 personalised CBT techniques per student, drawn from an 11-entry intervention library:

| Condition Trigger | Technique |
|---|---|
| `attention_LOW` | Mindful Breathing |
| `impulse_LOW` | Stop-Think-Act |
| `working_mem_LOW` | Chunking and Repetition |
| `emotional_LOW` | Emotion Check-In Journal |
| `task_persist_LOW` | Pomodoro Focus Blocks |
| `fidget_FREQ` | Sensory Regulation Breaks |
| `blurt_FREQ` | Hand-Raise Habit |
| `organize_DIFF` | Task Decomposition |
| `memory_POOR` | Spaced Repetition Review |
| `impulse_ev_HIGH` | Impulse Delay Training |
| `deficit_HIGH` | Cognitive Restructuring |

## Attention Level Classification

| Score Range | Level | Game Difficulty |
|---|---|---|
| < 0.35 | Low Risk | Hard |
| 0.35 – 0.59 | Moderate Deficit | Medium |
| ≥ 0.60 | High Deficit | Easy |

The attention deficit score is computed as:
```
1 − (0.30 × attention + 0.25 × impulse + 0.20 × working_mem
     + 0.15 × emotional + 0.10 × task_persist)
```
All inputs are normalised to [0, 1].

## License

Academic research prototype. Patent pending — VNR VJIET, February 2026.
All rights reserved.
