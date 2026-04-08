import os
import sys
import json
import argparse
from datetime import datetime

# Ensure the project root is on sys.path so `from src.X import ...` works
# whether this file is run as `python src/main.py` or `python -m src.main`.
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from src.preprocess    import run_preprocessing
from src.mining        import run_mining
from src.cbt_engine    import run_cbt_engine
from src.feedback_loop import run_feedback_loop

# ── CONSTANTS ──────────────────────────────────────────────────────────────────

PIPELINE_LOG_PATH = "data/pipeline_log.json"


# ── FUNCTION 1: print_banner ───────────────────────────────────────────────────

def print_banner() -> None:
    """Print the CogniMind system banner to stdout."""
    print("═══════════════════════════════════════════")
    print("  CogniMind — Cognitive Neuroscience System")
    print("  Intelligent Attention Monitoring & CBT")
    print("  VNR VJIET · Patent Filed Feb 2026")
    print("═══════════════════════════════════════════")


# ── FUNCTION 2: log_step ──────────────────────────────────────────────────────

def log_step(
    step_name:   str,
    status:      str,
    message:     str,
    log_entries: list,
) -> None:
    """
    Record one pipeline step in the log list and print it immediately.
    """
    entry = {
        "step":      step_name,
        "status":    status,
        "message":   message,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    log_entries.append(entry)
    print(f"[{status}] {step_name}: {message}")


# ── FUNCTION 3: run_pipeline ──────────────────────────────────────────────────

def run_pipeline(skip_steps: list = None) -> list:
    """
    Execute the full CogniMind Python pipeline in module order:
      M-130 Preprocessing → M-140 Mining → M-150 CBT Engine → M-170 Feedback Loop

    Any step listed in skip_steps is silently bypassed.
    Exceptions in individual steps are caught and logged — they do not
    abort the remaining steps.

    Returns the list of log entry dicts.
    """
    if skip_steps is None:
        skip_steps = []

    log_entries = []

    print_banner()
    print(f"\nPipeline started at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    # ── STEP 1 — Preprocessing (M-130) ────────────────────────────────────────
    if "preprocessing" not in skip_steps:
        try:
            df = run_preprocessing()
            log_step(
                "Preprocessing (M-130)", "OK",
                f"Processed {len(df)} students → data/processed_features.csv",
                log_entries,
            )
        except Exception as exc:
            log_step("Preprocessing (M-130)", "ERROR", str(exc), log_entries)
    else:
        log_step("Preprocessing (M-130)", "SKIPPED", "Step skipped by user.", log_entries)

    # ── STEP 2 — Pattern Mining (M-140) ───────────────────────────────────────
    if "mining" not in skip_steps:
        try:
            rules = run_mining()
            log_step(
                "Pattern Mining (M-140)", "OK",
                f"Discovered {len(rules)} association rules → data/mining_results.json",
                log_entries,
            )
        except Exception as exc:
            log_step("Pattern Mining (M-140)", "ERROR", str(exc), log_entries)
    else:
        log_step("Pattern Mining (M-140)", "SKIPPED", "Step skipped by user.", log_entries)

    # ── STEP 3 — CBT Engine (M-150) ───────────────────────────────────────────
    if "cbt" not in skip_steps:
        try:
            plans = run_cbt_engine()
            log_step(
                "CBT Engine (M-150)", "OK",
                f"Generated {len(plans)} CBT plans → data/cbt_plans.json",
                log_entries,
            )
        except Exception as exc:
            log_step("CBT Engine (M-150)", "ERROR", str(exc), log_entries)
    else:
        log_step("CBT Engine (M-150)", "SKIPPED", "Step skipped by user.", log_entries)

    # ── STEP 4 — Feedback Loop (M-170) ────────────────────────────────────────
    if "feedback" not in skip_steps:
        try:
            feedback = run_feedback_loop()
            log_step(
                "Feedback Loop (M-170)", "OK",
                f"Processed {len(feedback)} feedback entries → data/feedback_report.json",
                log_entries,
            )
        except Exception as exc:
            log_step("Feedback Loop (M-170)", "ERROR", str(exc), log_entries)
    else:
        log_step("Feedback Loop (M-170)", "SKIPPED", "Step skipped by user.", log_entries)

    # ── Save pipeline log ──────────────────────────────────────────────────────
    os.makedirs(os.path.dirname(PIPELINE_LOG_PATH) or ".", exist_ok=True)
    with open(PIPELINE_LOG_PATH, "w", encoding="utf-8") as f:
        json.dump(log_entries, f, indent=2)

    # ── Print summary table ────────────────────────────────────────────────────
    print()
    print("═══════════════════════════")
    print("Pipeline Summary")
    print("═══════════════════════════")
    for entry in log_entries:
        print(f"  {entry['step']:<30} {entry['status']}")

    print()
    print(f"Pipeline finished at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Log saved to {PIPELINE_LOG_PATH}")
    print("Run dashboard:  streamlit run src/dashboard.py")

    return log_entries


# ── FUNCTION 4: main ──────────────────────────────────────────────────────────

def main() -> None:
    """
    CLI entry point for the CogniMind pipeline runner.
    Supports launching the survey app, the dashboard, or the full pipeline
    with optional step skipping.
    """
    parser = argparse.ArgumentParser(
        description="CogniMind Pipeline Runner",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python src/main.py                          # run full pipeline\n"
            "  python src/main.py --skip mining feedback   # skip steps\n"
            "  python src/main.py --survey                 # launch survey app\n"
            "  python src/main.py --dashboard              # launch dashboard\n"
        ),
    )

    parser.add_argument(
        "--skip",
        nargs="*",
        default=[],
        metavar="STEP",
        help="Steps to skip: preprocessing mining cbt feedback",
    )
    parser.add_argument(
        "--survey",
        action="store_true",
        help="Launch survey app instead of running pipeline",
    )
    parser.add_argument(
        "--dashboard",
        action="store_true",
        help="Launch dashboard instead of running pipeline",
    )

    args = parser.parse_args()

    if args.survey:
        os.system("python -m streamlit run src/survey_app.py")
        return

    if args.dashboard:
        os.system("python -m streamlit run src/dashboard.py")
        return

    run_pipeline(skip_steps=args.skip)


# ── MAIN BLOCK ─────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    main()
