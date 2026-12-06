import json
import os
import time
from datetime import datetime

from analysis.pipeline import load_data, standardize, filter_data, clean_data, analyze
from analysis.visuals import make_static_graphs, make_animations

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "driving_log.csv")
CLEAN_PATH = os.path.join(BASE_DIR, "data", "cleaned_driving_log.csv")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
STATIC_DIR = os.path.join(OUTPUT_DIR, "static")
ANIM_DIR = os.path.join(OUTPUT_DIR, "animations")
TABLES_DIR = os.path.join(OUTPUT_DIR, "tables")

START_S = 20
END_S = 220


def run_all():
    """Run every stage: load, standardize, filter, clean, analyze, visualize, export."""
    started = time.perf_counter()

    raw = load_data(DATA_PATH)
    df, failures = standardize(raw)
    filtered = filter_data(df, START_S, END_S)
    cleaned, summary = clean_data(filtered)
    results = analyze(cleaned)

    os.makedirs(TABLES_DIR, exist_ok=True)
    cleaned.to_csv(CLEAN_PATH, index=False)
    make_static_graphs(cleaned, STATIC_DIR)
    make_animations(cleaned, ANIM_DIR)

    info = {
        "raw_rows": len(raw),
        "conversion_failures": failures,
        "filter_start_s": START_S,
        "filter_end_s": END_S,
        "rows_after_filter": len(filtered),
        **summary,
        "processing_time_s": round(time.perf_counter() - started, 3),
        "last_run": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    with open(os.path.join(TABLES_DIR, "results.json"), "w") as f:
        json.dump(results, f, indent=2)
    with open(os.path.join(TABLES_DIR, "cleaning_summary.json"), "w") as f:
        json.dump(info, f, indent=2)

    return results, info


def load_saved():
    """Read the last saved results, or (None, None) if there are none yet."""
    try:
        with open(os.path.join(TABLES_DIR, "results.json")) as f:
            results = json.load(f)
        with open(os.path.join(TABLES_DIR, "cleaning_summary.json")) as f:
            info = json.load(f)
        return results, info
    except (FileNotFoundError, json.JSONDecodeError):
        return None, None