"""
AIRNAV OPERATION SYSTEM - ATC SCHEDULING CONTROL PANEL
======================================================
Optimasi Penjadwalan Pegawai Air Traffic Controller (ATC)
menggunakan Harmony Search Algorithm (Studi Kasus AIRNAV)
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import copy
import time
import random

# ============================================================
# PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="AIRNAV ATC Scheduling System",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# CUSTOM CSS - ATC CONTROL ROOM STYLE
# ============================================================
st.markdown("""
<style>
    /* Import fonts */
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;600;700;800;900&family=Rajdhani:wght@300;400;500;600;700&family=Share+Tech+Mono&display=swap');

    /* Root variables */
    :root {
        --bg-primary: #0a0e1a;
        --bg-secondary: #0f1629;
        --bg-card: #141b2d;
        --bg-card-hover: #1a2340;
        --border-color: #1e3a5f;
        --border-glow: #00d4ff;
        --text-primary: #e0e6ed;
        --text-secondary: #8892a4;
        --accent-cyan: #00d4ff;
        --accent-green: #00e676;
        --accent-yellow: #ffc107;
        --accent-red: #ff1744;
        --accent-orange: #ff9100;
        --accent-blue: #2979ff;
        --gradient-cyan: linear-gradient(135deg, #00d4ff, #0091ea);
        --gradient-green: linear-gradient(135deg, #00e676, #00c853);
        --gradient-red: linear-gradient(135deg, #ff1744, #d50000);
    }

    /* Global */
    .stApp {
        background: var(--bg-primary) !important;
        color: var(--text-primary) !important;
    }

    /* Main block background */
    .block-container {
        padding-top: 1rem !important;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0a0e1a 0%, #0f1629 50%, #0a1628 100%) !important;
        border-right: 1px solid var(--border-color) !important;
    }
    [data-testid="stSidebar"] .stMarkdown p,
    [data-testid="stSidebar"] .stMarkdown li,
    [data-testid="stSidebar"] label {
        color: var(--text-primary) !important;
    }

    /* Headers */
    h1, h2, h3, h4 {
        color: var(--accent-cyan) !important;
        font-family: 'Orbitron', monospace !important;
    }
    h1 { font-size: 1.6rem !important; letter-spacing: 3px !important; }
    h2 { font-size: 1.2rem !important; letter-spacing: 2px !important; }
    h3 { font-size: 1rem !important; letter-spacing: 1px !important; }

    /* Metric cards */
    [data-testid="stMetric"] {
        background: var(--bg-card) !important;
        border: 1px solid var(--border-color) !important;
        border-radius: 12px !important;
        padding: 16px 20px !important;
        box-shadow: 0 0 15px rgba(0, 212, 255, 0.05) !important;
    }
    [data-testid="stMetric"] label {
        color: var(--text-secondary) !important;
        font-family: 'Rajdhani', sans-serif !important;
        font-size: 0.85rem !important;
        text-transform: uppercase !important;
        letter-spacing: 1.5px !important;
    }
    [data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: var(--accent-cyan) !important;
        font-family: 'Orbitron', monospace !important;
        font-size: 1.8rem !important;
    }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #0d47a1, #1565c0) !important;
        color: #ffffff !important;
        border: 1px solid var(--accent-cyan) !important;
        border-radius: 8px !important;
        font-family: 'Rajdhani', sans-serif !important;
        font-weight: 600 !important;
        font-size: 1rem !important;
        letter-spacing: 1.5px !important;
        text-transform: uppercase !important;
        padding: 0.6rem 1.5rem !important;
        transition: all 0.3s ease !important;
        width: 100% !important;
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #1565c0, #1e88e5) !important;
        box-shadow: 0 0 20px rgba(0, 212, 255, 0.3) !important;
        transform: translateY(-1px) !important;
    }

    /* DataFrames / Tables */
    [data-testid="stDataFrame"] {
        border: 1px solid var(--border-color) !important;
        border-radius: 8px !important;
    }

    /* Select boxes */
    [data-testid="stSelectbox"] label {
        color: var(--text-secondary) !important;
        font-family: 'Rajdhani', sans-serif !important;
        text-transform: uppercase !important;
        letter-spacing: 1px !important;
    }

    /* Radio */
    .stRadio label {
        color: var(--text-primary) !important;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
        background: var(--bg-card) !important;
        border-radius: 10px !important;
        padding: 4px !important;
    }
    .stTabs [data-baseweb="tab"] {
        background: transparent !important;
        color: var(--text-secondary) !important;
        border-radius: 8px !important;
        font-family: 'Rajdhani', sans-serif !important;
        font-weight: 600 !important;
        letter-spacing: 1px !important;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #0d47a1, #1565c0) !important;
        color: #ffffff !important;
    }

    /* Expander */
    [data-testid="stExpander"] {
        background: var(--bg-card) !important;
        border: 1px solid var(--border-color) !important;
        border-radius: 10px !important;
    }

    /* Custom classes */
    .header-container {
        background: linear-gradient(135deg, #0a1628 0%, #0f1f3d 50%, #0a1628 100%);
        border: 1px solid #1e3a5f;
        border-radius: 16px;
        padding: 24px 32px;
        text-align: center;
        margin-bottom: 24px;
        position: relative;
        overflow: hidden;
    }
    .header-container::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 2px;
        background: linear-gradient(90deg, transparent, #00d4ff, transparent);
    }
    .header-title {
        font-family: 'Orbitron', monospace;
        font-size: 1.5rem;
        font-weight: 800;
        color: #00d4ff;
        letter-spacing: 5px;
        margin: 0;
        text-shadow: 0 0 20px rgba(0,212,255,0.3);
    }
    .header-subtitle {
        font-family: 'Rajdhani', sans-serif;
        font-size: 1rem;
        color: #8892a4;
        letter-spacing: 3px;
        margin-top: 8px;
        text-transform: uppercase;
    }

    .status-panel {
        background: var(--bg-card);
        border: 1px solid var(--border-color);
        border-radius: 12px;
        padding: 16px 20px;
        margin-bottom: 12px;
    }
    .status-stable {
        border-left: 4px solid #00e676 !important;
    }
    .status-warning {
        border-left: 4px solid #ffc107 !important;
    }
    .status-critical {
        border-left: 4px solid #ff1744 !important;
    }

    .alert-box {
        border-radius: 10px;
        padding: 14px 18px;
        margin: 8px 0;
        font-family: 'Rajdhani', sans-serif;
        font-size: 0.95rem;
        letter-spacing: 0.5px;
    }
    .alert-green {
        background: rgba(0, 230, 118, 0.08);
        border: 1px solid rgba(0, 230, 118, 0.3);
        color: #00e676;
    }
    .alert-yellow {
        background: rgba(255, 193, 7, 0.08);
        border: 1px solid rgba(255, 193, 7, 0.3);
        color: #ffc107;
    }
    .alert-red {
        background: rgba(255, 23, 68, 0.08);
        border: 1px solid rgba(255, 23, 68, 0.3);
        color: #ff1744;
    }

    .info-card {
        background: var(--bg-card);
        border: 1px solid var(--border-color);
        border-radius: 12px;
        padding: 20px;
        margin: 8px 0;
    }

    .algo-label {
        background: linear-gradient(135deg, #0d47a1, #1a237e);
        border: 1px solid #2979ff;
        border-radius: 8px;
        padding: 10px 16px;
        text-align: center;
        font-family: 'Share Tech Mono', monospace;
        font-size: 0.85rem;
        color: #82b1ff;
        letter-spacing: 1.5px;
        margin: 12px 0;
    }

    .timestamp {
        font-family: 'Share Tech Mono', monospace;
        font-size: 0.75rem;
        color: #546e7a;
        letter-spacing: 1px;
    }

    /* Plotly chart backgrounds */
    .js-plotly-plot .plotly .main-svg {
        background: transparent !important;
    }

    /* Scrollbar */
    ::-webkit-scrollbar { width: 6px; height: 6px; }
    ::-webkit-scrollbar-track { background: var(--bg-primary); }
    ::-webkit-scrollbar-thumb { background: var(--border-color); border-radius: 3px; }
    ::-webkit-scrollbar-thumb:hover { background: var(--accent-cyan); }

    /* Progress bar */
    .stProgress > div > div {
        background: var(--gradient-cyan) !important;
    }
</style>
""", unsafe_allow_html=True)


# ============================================================
# DATA DEFINITIONS
# ============================================================

EMPLOYEES = [
    {"id": 1,  "name": "Andi Pratama",    "leave": False, "training": False},
    {"id": 2,  "name": "Budi Santoso",    "leave": False, "training": False},
    {"id": 3,  "name": "Citra Dewi",      "leave": True,  "training": False},
    {"id": 4,  "name": "Dimas Aditya",    "leave": False, "training": True},
    {"id": 5,  "name": "Eka Putri",       "leave": False, "training": False},
    {"id": 6,  "name": "Fajar Nugroho",   "leave": False, "training": False},
    {"id": 7,  "name": "Gita Rahayu",     "leave": False, "training": False},
    {"id": 8,  "name": "Hendra Wijaya",   "leave": False, "training": False},
    {"id": 9,  "name": "Intan Permata",   "leave": False, "training": False},
    {"id": 10, "name": "Joko Susilo",     "leave": False, "training": False},
    {"id": 11, "name": "Kartika Sari",    "leave": True,  "training": False},
    {"id": 12, "name": "Lukman Hakim",    "leave": False, "training": False},
]

DAYS = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]

SHIFTS = {
    "HIGH": {
        "Pagi 1":  {"start": 6.0,  "end": 12.0, "hours": 6, "type": "pagi"},
        "Pagi 2":  {"start": 8.0,  "end": 14.0, "hours": 6, "type": "pagi"},
        "Siang 1": {"start": 14.0, "end": 18.5, "hours": 4.5, "type": "siang"},
        "Siang 2": {"start": 15.5, "end": 20.0, "hours": 4.5, "type": "siang"},
        "Malam 1": {"start": 20.0, "end": 28.0, "hours": 8, "type": "malam"},
        "Malam 2": {"start": 22.0, "end": 30.0, "hours": 8, "type": "malam"},
    },
    "MEDIUM": {
        "Pagi":  {"start": 6.0,  "end": 12.0, "hours": 6, "type": "pagi"},
        "Siang": {"start": 12.0, "end": 18.0, "hours": 6, "type": "siang"},
        "Malam": {"start": 18.0, "end": 23.0, "hours": 5, "type": "malam"},
    },
    "LOW": {
        "Pagi":  {"start": 6.5,  "end": 13.0, "hours": 6.5, "type": "pagi"},
        "Siang": {"start": 13.0, "end": 19.0, "hours": 6, "type": "siang"},
    },
}

SHIFT_TIME_LABELS = {
    "HIGH": {
        "Pagi 1": "06:00–12:00", "Pagi 2": "08:00–14:00",
        "Siang 1": "14:00–18:30", "Siang 2": "15:30–20:00",
        "Malam 1": "20:00–04:00", "Malam 2": "22:00–06:00",
    },
    "MEDIUM": {
        "Pagi": "06:00–12:00", "Siang": "12:00–18:00", "Malam": "18:00–23:00",
    },
    "LOW": {
        "Pagi": "06:30–13:00", "Siang": "13:00–19:00",
    },
}


# ============================================================
# CONSTRAINT CHECKING
# ============================================================

def get_shift_end_hour(shift_info):
    """Return the real end hour, handling overnight shifts."""
    return shift_info["end"]  # Already encoded as >24 for overnight


def check_rest_between_shifts(prev_shift_info, curr_shift_info):
    """Check minimum 11 hours rest between shifts."""
    prev_end = get_shift_end_hour(prev_shift_info)
    curr_start = curr_shift_info["start"]
    # Next day, so add 24
    rest_hours = (curr_start + 24) - prev_end
    return rest_hours >= 11


def evaluate_hard_constraints(schedule, traffic, available_employees):
    """Evaluate hard constraint violations. Returns penalty count."""
    shifts_def = SHIFTS[traffic]
    shift_names = list(shifts_def.keys())
    violations = 0
    violation_details = []

    max_consecutive_days = 5 if traffic == "HIGH" else 6

    for emp in available_employees:
        emp_id = emp["id"]
        consecutive_work = 0
        night_consecutive = 0
        rest_required = 0  # days of mandatory rest remaining
        prev_shift = None

        for day_idx, day in enumerate(DAYS):
            assigned = schedule.get((emp_id, day_idx), None)

            if assigned is not None and assigned != "OFF":
                # Safe lookup: skip if shift doesn't exist in current traffic category
                if assigned not in shifts_def:
                    continue

                # Check mandatory rest after night shifts
                if rest_required > 0:
                    violations += 1
                    violation_details.append(
                        f"{emp['name']}: Harus istirahat pada {day} (sisa {rest_required} hari rest setelah malam)"
                    )
                    rest_required -= 1

                consecutive_work += 1
                shift_info = shifts_def[assigned]

                # Check max work hours per shift type
                if traffic == "HIGH":
                    max_hours = 10 if shift_info["type"] == "malam" else 8
                else:
                    max_hours = 12
                if shift_info["hours"] > max_hours:
                    violations += 1
                    violation_details.append(
                        f"{emp['name']}: Shift {assigned} pada {day} melebihi {max_hours} jam"
                    )

                # Check consecutive days
                if consecutive_work > max_consecutive_days:
                    violations += 1
                    violation_details.append(
                        f"{emp['name']}: Bekerja > {max_consecutive_days} hari berturut pada {day}"
                    )

                # Night shift logic
                if shift_info["type"] == "malam":
                    night_consecutive += 1
                    if night_consecutive > 2:
                        violations += 1
                        violation_details.append(
                            f"{emp['name']}: > 2 shift malam berturut pada {day}"
                        )
                else:
                    # After night shifts, enforce rest
                    if night_consecutive == 1:
                        # After 1 night → need ~30 hours rest (= 1 day OFF)
                        # But they're working now, so it's a violation if no gap
                        if prev_shift is not None and prev_shift in shifts_def and shifts_def[prev_shift]["type"] == "malam":
                            violations += 1
                            violation_details.append(
                                f"{emp['name']}: Kurang istirahat 30 jam setelah 1 shift malam pada {day}"
                            )
                    elif night_consecutive >= 2:
                        # After 2 nights → need ~54 hours rest (= 2 days OFF)
                        violations += 2
                        violation_details.append(
                            f"{emp['name']}: Kurang istirahat 54 jam setelah 2 shift malam pada {day}"
                        )
                    night_consecutive = 0

                # Check rest between shifts (compare with previous day)
                if prev_shift is not None and prev_shift != "OFF" and prev_shift in shifts_def:
                    prev_info = shifts_def[prev_shift]
                    curr_info = shifts_def[assigned]
                    if not check_rest_between_shifts(prev_info, curr_info):
                        violations += 1
                        violation_details.append(
                            f"{emp['name']}: Kurang istirahat 11 jam antara {prev_shift} dan {assigned} pada {day}"
                        )

                prev_shift = assigned
            else:
                # Day off
                if rest_required > 0:
                    rest_required -= 1
                # Set rest requirement when transitioning from night shifts
                if night_consecutive == 1:
                    rest_required = 0  # 1 day OFF is enough for 30h rest
                elif night_consecutive >= 2:
                    rest_required = 1  # Need 1 more day OFF after this one for 54h rest
                consecutive_work = 0
                night_consecutive = 0
                prev_shift = None

    return violations, violation_details


# ============================================================
# FATIGUE MODEL
# ============================================================

def calculate_fatigue(schedule, traffic, available_employees):
    """Calculate fatigue score per employee."""
    shifts_def = SHIFTS[traffic]
    fatigue_scores = {}

    for emp in available_employees:
        emp_id = emp["id"]
        score = 0
        consecutive = 0
        night_streak = 0

        for day_idx in range(len(DAYS)):
            assigned = schedule.get((emp_id, day_idx), None)
            if assigned is not None and assigned != "OFF":
                # Safe lookup: skip if shift doesn't exist in current traffic category
                if assigned not in shifts_def:
                    consecutive = 0
                    night_streak = 0
                    continue

                shift_info = shifts_def[assigned]
                # Base fatigue by shift type
                if shift_info["type"] == "pagi":
                    score += 1
                elif shift_info["type"] == "siang":
                    score += 2
                elif shift_info["type"] == "malam":
                    score += 3
                    night_streak += 1
                    # Escalating penalty for consecutive nights
                    if night_streak >= 2:
                        score += 2  # Extra penalty for 2nd+ consecutive night

                if shift_info["type"] != "malam":
                    # Working right after night shift without rest
                    if night_streak >= 1:
                        score += 2  # Post-night fatigue penalty
                    night_streak = 0

                consecutive += 1
                # Consecutive work bonus
                if consecutive > 1:
                    score += 2
            else:
                consecutive = 0
                night_streak = 0

        fatigue_scores[emp_id] = score

    return fatigue_scores


def get_fatigue_level(score):
    """Classify fatigue level."""
    if score <= 10:
        return "Low", "#00e676"
    elif score <= 20:
        return "Medium", "#ffc107"
    else:
        return "High", "#ff1744"


# ============================================================
# HARMONY SEARCH ALGORITHM
# ============================================================

def generate_random_schedule(traffic, available_employees):
    """Generate a single random schedule with smarter initialization."""
    shifts_def = SHIFTS[traffic]
    shift_names = list(shifts_def.keys())
    schedule = {}
    num_emp = len(available_employees)

    # Track per-employee stats for smarter assignment
    emp_night_count = {e["id"]: 0 for e in available_employees}
    emp_work_days = {e["id"]: 0 for e in available_employees}

    for day_idx in range(len(DAYS)):
        # Ensure every shift type has at least 1 person (round-robin)
        available_ids = [e["id"] for e in available_employees]
        random.shuffle(available_ids)

        assigned_today = set()

        # First: fill each shift slot with one person
        for i, shift_name in enumerate(shift_names):
            if i < len(available_ids):
                emp_id = available_ids[i]
                shift_info = shifts_def[shift_name]

                # Skip night assignment if employee already has 2 nights
                if shift_info["type"] == "malam" and emp_night_count[emp_id] >= 2:
                    # Try to find someone else
                    swapped = False
                    for alt_id in available_ids[len(shift_names):]:
                        if alt_id not in assigned_today and emp_night_count[alt_id] < 2:
                            emp_id = alt_id
                            swapped = True
                            break
                    if not swapped:
                        emp_id = available_ids[i]  # Fallback

                schedule[(emp_id, day_idx)] = shift_name
                assigned_today.add(emp_id)
                emp_work_days[emp_id] = emp_work_days.get(emp_id, 0) + 1
                if shift_info["type"] == "malam":
                    emp_night_count[emp_id] += 1

        # Remaining employees: random assignment or OFF
        for emp in available_employees:
            emp_id = emp["id"]
            if emp_id not in assigned_today:
                # Give OFF if already worked enough days
                if emp_work_days.get(emp_id, 0) >= 5:
                    schedule[(emp_id, day_idx)] = "OFF"
                elif random.random() < 0.25:
                    schedule[(emp_id, day_idx)] = "OFF"
                else:
                    # Pick a non-night shift preferably
                    non_night = [s for s in shift_names if shifts_def[s]["type"] != "malam"]
                    if non_night and random.random() < 0.7:
                        schedule[(emp_id, day_idx)] = random.choice(non_night)
                    else:
                        if emp_night_count[emp_id] < 2:
                            schedule[(emp_id, day_idx)] = random.choice(shift_names)
                        else:
                            schedule[(emp_id, day_idx)] = random.choice(non_night) if non_night else "OFF"
                    if schedule[(emp_id, day_idx)] != "OFF":
                        emp_work_days[emp_id] = emp_work_days.get(emp_id, 0) + 1
                        if schedule[(emp_id, day_idx)] in shifts_def and shifts_def[schedule[(emp_id, day_idx)]]["type"] == "malam":
                            emp_night_count[emp_id] += 1

    return schedule


def fitness_function(schedule, traffic, available_employees):
    """
    Evaluate fitness of a schedule.
    Lower = better.
    Combines hard constraint violations + soft constraint penalties + fatigue.
    """
    # Hard constraints
    hard_violations, _ = evaluate_hard_constraints(schedule, traffic, available_employees)

    # Fatigue
    fatigue_scores = calculate_fatigue(schedule, traffic, available_employees)
    total_fatigue = sum(fatigue_scores.values())
    max_fatigue = max(fatigue_scores.values()) if fatigue_scores else 0
    fatigue_variance = np.var(list(fatigue_scores.values())) if fatigue_scores else 0

    # Night shift count
    shifts_def = SHIFTS[traffic]
    night_count = 0
    for key, val in schedule.items():
        if val != "OFF" and val in shifts_def:
            if shifts_def[val]["type"] == "malam":
                night_count += 1

    # Workload distribution (variance of shifts per employee)
    shift_counts = {}
    for emp in available_employees:
        emp_id = emp["id"]
        count = sum(1 for d in range(len(DAYS))
                    if schedule.get((emp_id, d)) not in [None, "OFF"])
        shift_counts[emp_id] = count
    workload_variance = np.var(list(shift_counts.values())) if shift_counts else 0

    # Coverage: ensure each day has minimum staff AND each shift slot is filled
    shift_types = list(shifts_def.keys())
    coverage_penalty = 0
    for day_idx in range(len(DAYS)):
        day_staff = sum(1 for emp in available_employees
                       if schedule.get((emp["id"], day_idx)) not in [None, "OFF"])
        if day_staff < len(shift_types):
            coverage_penalty += (len(shift_types) - day_staff) * 10

        # Check each shift type has at least 1 person assigned
        for shift_name in shift_types:
            has_person = any(
                schedule.get((emp["id"], day_idx)) == shift_name
                for emp in available_employees
            )
            if not has_person:
                coverage_penalty += 8  # Penalty for unfilled shift slot

    # Combined fitness (lower is better)
    fitness = (
        hard_violations * 500 +       # Very heavy penalty for violations
        total_fatigue * 3 +            # Minimize total fatigue
        max_fatigue * 15 +             # Strongly minimize peak fatigue
        fatigue_variance * 8 +         # Strongly penalize uneven distribution
        night_count * 3 +              # Minimize night shifts
        workload_variance * 5 +        # Even workload
        coverage_penalty               # Ensure coverage
    )

    return fitness


def harmony_search(traffic, available_employees, hms=15, hmcr=0.85, par=0.35,
                   max_iter=200, progress_callback=None, initial_schedule=None):
    """
    Harmony Search Algorithm for ATC scheduling.

    Parameters:
    - hms: Harmony Memory Size
    - hmcr: Harmony Memory Considering Rate
    - par: Pitch Adjusting Rate
    - max_iter: Maximum iterations
    - initial_schedule: Seed schedule to guarantee improvement
    """
    shifts_def = SHIFTS[traffic]
    shift_names = list(shifts_def.keys())
    options = shift_names + ["OFF"]

    # Step 1: Initialize Harmony Memory (seed with initial schedule)
    harmony_memory = []
    if initial_schedule:
        init_fit = fitness_function(initial_schedule, traffic, available_employees)
        harmony_memory.append((copy.deepcopy(initial_schedule), init_fit))
    for _ in range(hms - len(harmony_memory)):
        schedule = generate_random_schedule(traffic, available_employees)
        fit = fitness_function(schedule, traffic, available_employees)
        harmony_memory.append((schedule, fit))

    # Sort by fitness (ascending = better)
    harmony_memory.sort(key=lambda x: x[1])

    best_fitness_history = []
    avg_fitness_history = []

    # Step 2: Iterate
    for iteration in range(max_iter):
        new_harmony = {}

        for emp in available_employees:
            emp_id = emp["id"]
            for day_idx in range(len(DAYS)):
                if random.random() < hmcr:
                    # Pick from harmony memory
                    mem_idx = random.randint(0, hms - 1)
                    value = harmony_memory[mem_idx][0].get((emp_id, day_idx), "OFF")

                    # Pitch adjustment
                    if random.random() < par:
                        # Slight modification
                        if random.random() < 0.5 and value != "OFF":
                            # Change to adjacent shift
                            idx = shift_names.index(value) if value in shift_names else 0
                            delta = random.choice([-1, 1])
                            new_idx = max(0, min(len(shift_names) - 1, idx + delta))
                            value = shift_names[new_idx]
                        else:
                            value = random.choice(options)

                    new_harmony[(emp_id, day_idx)] = value
                else:
                    # Random selection
                    new_harmony[(emp_id, day_idx)] = random.choice(options)

        new_fit = fitness_function(new_harmony, traffic, available_employees)

        # Replace worst if better
        worst_fit = harmony_memory[-1][1]
        if new_fit < worst_fit:
            harmony_memory[-1] = (new_harmony, new_fit)
            harmony_memory.sort(key=lambda x: x[1])

        best_fitness_history.append(harmony_memory[0][1])
        avg_fitness_history.append(np.mean([h[1] for h in harmony_memory]))

        if progress_callback:
            progress_callback(iteration, max_iter, harmony_memory[0][1])

    best_schedule, best_fitness = harmony_memory[0]
    return best_schedule, best_fitness, best_fitness_history, avg_fitness_history


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_available_employees():
    """Filter out employees on leave or training."""
    return [e for e in EMPLOYEES if not e["leave"] and not e["training"]]


def schedule_to_dataframe(schedule, traffic, available_employees):
    """Convert schedule dict to a displayable DataFrame."""
    shifts_def = SHIFTS[traffic]
    rows = []
    for emp in available_employees:
        row = {"Pegawai": emp["name"]}
        for day_idx, day in enumerate(DAYS):
            val = schedule.get((emp["id"], day_idx), "OFF")
            row[day] = val if val else "OFF"
        rows.append(row)
    return pd.DataFrame(rows)


def get_shift_distribution(schedule, traffic, available_employees):
    """Count how many of each shift type are used."""
    shifts_def = SHIFTS[traffic]
    dist = {}
    for key, val in schedule.items():
        if val != "OFF" and val is not None:
            dist[val] = dist.get(val, 0) + 1
    return dist


def generate_recommendations(fatigue_scores, schedule, traffic, available_employees):
    """Generate actionable recommendations."""
    recs = []
    shifts_def = SHIFTS[traffic]

    # High fatigue employees
    for emp in available_employees:
        score = fatigue_scores.get(emp["id"], 0)
        level, _ = get_fatigue_level(score)
        if level == "High":
            recs.append({
                "type": "critical",
                "icon": "🔴",
                "message": f"{emp['name']} memiliki fatigue tinggi (skor: {score}). "
                           f"Rekomendasikan pengurangan shift malam dan penambahan hari libur."
            })
        elif level == "Medium":
            recs.append({
                "type": "warning",
                "icon": "🟡",
                "message": f"{emp['name']} memiliki fatigue sedang (skor: {score}). "
                           f"Pertimbangkan redistribusi beban kerja."
            })

    # Night shift concentration
    night_employees = {}
    for emp in available_employees:
        emp_id = emp["id"]
        nights = sum(1 for d in range(len(DAYS))
                    if schedule.get((emp_id, d)) not in [None, "OFF"]
                    and schedule.get((emp_id, d)) in shifts_def
                    and shifts_def[schedule.get((emp_id, d))]["type"] == "malam")
        if nights >= 3:
            night_employees[emp["name"]] = nights

    if night_employees:
        for name, count in night_employees.items():
            recs.append({
                "type": "warning",
                "icon": "🌙",
                "message": f"{name} memiliki {count} shift malam dalam seminggu. "
                           f"Sebaiknya didistribusikan ke pegawai lain."
            })

    # Coverage check
    for day_idx, day in enumerate(DAYS):
        staff = sum(1 for emp in available_employees
                   if schedule.get((emp["id"], day_idx)) not in [None, "OFF"])
        if staff < 3:
            recs.append({
                "type": "critical",
                "icon": "⚠️",
                "message": f"Hari {day} hanya memiliki {staff} pegawai. Minimum 3 diperlukan."
            })

    if not recs:
        recs.append({
            "type": "stable",
            "icon": "✅",
            "message": "Semua parameter dalam batas normal. Jadwal optimal."
        })

    return recs


def generate_ai_explanation(fatigue_scores, schedule, traffic, available_employees):
    """Generate AI-style explanation of fatigue causes."""
    shifts_def = SHIFTS[traffic]
    explanations = []

    for emp in available_employees:
        emp_id = emp["id"]
        score = fatigue_scores.get(emp_id, 0)
        level, _ = get_fatigue_level(score)

        if level in ["Medium", "High"]:
            causes = []
            night_count = 0
            consecutive = 0
            max_consecutive = 0

            for d in range(len(DAYS)):
                assigned = schedule.get((emp_id, d))
                if assigned not in [None, "OFF"]:
                    consecutive += 1
                    max_consecutive = max(max_consecutive, consecutive)
                    if assigned in shifts_def and shifts_def[assigned]["type"] == "malam":
                        night_count += 1
                else:
                    consecutive = 0

            if night_count >= 2:
                causes.append(f"terdapat {night_count} shift malam yang meningkatkan akumulasi kelelahan")
            if max_consecutive >= 4:
                causes.append(f"bekerja {max_consecutive} hari berturut-turut tanpa istirahat memadai")

            total_shifts = sum(1 for d in range(len(DAYS))
                             if schedule.get((emp_id, d)) not in [None, "OFF"])
            if total_shifts >= 6:
                causes.append(f"total {total_shifts} shift dalam seminggu melebihi batas ideal")

            if causes:
                explanation = (
                    f"**{emp['name']}** (Fatigue: {level}, Skor: {score}): "
                    + "; ".join(causes) + "."
                )
                explanations.append(explanation)

    return explanations


# ============================================================
# STREAMLIT UI
# ============================================================

def main():
    # ---- HEADER ----
    st.markdown("""
    <div class="header-container">
        <p class="header-title">✈️ AIRNAV OPERATION SYSTEM</p>
        <p class="header-subtitle">ATC SCHEDULING CONTROL PANEL</p>
    </div>
    """, unsafe_allow_html=True)

    # ---- SIDEBAR ----
    with st.sidebar:
        st.markdown("""
        <div style="text-align:center; margin-bottom:20px;">
            <span style="font-family:'Orbitron',monospace; font-size:1.1rem; color:#00d4ff;
                         letter-spacing:2px;">CONTROL PANEL</span>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")

        # Traffic Category
        traffic_category = st.selectbox(
            "📡 TRAFFIC CATEGORY",
            ["HIGH", "MEDIUM", "LOW"],
            index=0,
            help="Pilih kategori traffic bandara"
        )

        st.markdown("---")

        # Shift Information
        st.markdown(f"### 📋 SHIFT INFO — {traffic_category}")
        for shift_name, time_label in SHIFT_TIME_LABELS[traffic_category].items():
            shift_type = SHIFTS[traffic_category][shift_name]["type"]
            if shift_type == "pagi":
                emoji = "🌅"
                color = "#00e676"
            elif shift_type == "siang":
                emoji = "☀️"
                color = "#ffc107"
            else:
                emoji = "🌙"
                color = "#ff1744"
            st.markdown(
                f'<span style="color:{color}; font-family:Share Tech Mono, monospace;">'
                f'{emoji} {shift_name}: {time_label}</span>',
                unsafe_allow_html=True
            )

        st.markdown("---")

        # Employee Status
        st.markdown("### 👥 PERSONNEL STATUS")
        available = get_available_employees()
        on_leave = [e for e in EMPLOYEES if e["leave"]]
        on_training = [e for e in EMPLOYEES if e["training"]]

        st.markdown(
            f'<span style="color:#00e676; font-family:Share Tech Mono;">● Active: {len(available)}</span>',
            unsafe_allow_html=True
        )
        st.markdown(
            f'<span style="color:#ffc107; font-family:Share Tech Mono;">● Cuti: {len(on_leave)}</span>',
            unsafe_allow_html=True
        )
        st.markdown(
            f'<span style="color:#2979ff; font-family:Share Tech Mono;">● Diklat: {len(on_training)}</span>',
            unsafe_allow_html=True
        )

        if on_leave:
            with st.expander("Pegawai Cuti"):
                for e in on_leave:
                    st.write(f"• {e['name']}")
        if on_training:
            with st.expander("Pegawai Diklat"):
                for e in on_training:
                    st.write(f"• {e['name']}")

        st.markdown("---")

        # Actions
        st.markdown("### ⚡ ACTIONS")
        btn_generate = st.button("🔄 GENERATE SCHEDULE", use_container_width=True)
        btn_optimize = st.button("🚀 RUN OPTIMIZATION", use_container_width=True)

        st.markdown("---")

        # Algorithm label
        st.markdown("""
        <div class="algo-label">
            🧬 OPTIMIZATION USING<br>HARMONY SEARCH ALGORITHM
        </div>
        """, unsafe_allow_html=True)

        # Timestamp
        st.markdown(
            f'<div class="timestamp">LAST UPDATE: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</div>',
            unsafe_allow_html=True
        )



    # ---- SESSION STATE ----
    if "schedule" not in st.session_state:
        st.session_state.schedule = None
    if "optimized_schedule" not in st.session_state:
        st.session_state.optimized_schedule = None
    if "fitness_history" not in st.session_state:
        st.session_state.fitness_history = None
    if "avg_fitness_history" not in st.session_state:
        st.session_state.avg_fitness_history = None
    if "initial_fitness" not in st.session_state:
        st.session_state.initial_fitness = None
    if "optimized_fitness" not in st.session_state:
        st.session_state.optimized_fitness = None
    if "current_traffic" not in st.session_state:
        st.session_state.current_traffic = None

    # Clear schedule if traffic category changed (prevents KeyError from mismatched shift names)
    if st.session_state.current_traffic != traffic_category:
        st.session_state.schedule = None
        st.session_state.optimized_schedule = None
        st.session_state.fitness_history = None
        st.session_state.avg_fitness_history = None
        st.session_state.initial_fitness = None
        st.session_state.optimized_fitness = None
        st.session_state.current_traffic = traffic_category

    available = get_available_employees()

    # ---- GENERATE SCHEDULE ----
    if btn_generate:
        with st.spinner("Generating initial schedule..."):
            schedule = generate_random_schedule(traffic_category, available)
            st.session_state.schedule = schedule
            st.session_state.optimized_schedule = None
            st.session_state.fitness_history = None
            st.session_state.avg_fitness_history = None
            st.session_state.initial_fitness = fitness_function(
                schedule, traffic_category, available
            )
            st.session_state.optimized_fitness = None
            st.session_state.current_traffic = traffic_category
        st.rerun()

    # ---- RUN OPTIMIZATION ----
    if btn_optimize:
        if st.session_state.schedule is None:
            st.warning("⚠️ Generate jadwal terlebih dahulu sebelum menjalankan optimasi.")
        else:
            progress_bar = st.progress(0, text="Initializing Harmony Search Algorithm...")
            status_text = st.empty()

            def update_progress(iteration, max_iter, best_fit):
                pct = (iteration + 1) / max_iter
                progress_bar.progress(
                    pct,
                    text=f"Iteration {iteration+1}/{max_iter} | Best Fitness: {best_fit:.1f}"
                )

            optimized, opt_fitness, fit_hist, avg_hist = harmony_search(
                traffic_category, available,
                hms=20, hmcr=0.88, par=0.35, max_iter=300,
                progress_callback=update_progress,
                initial_schedule=st.session_state.schedule
            )

            st.session_state.optimized_schedule = optimized
            st.session_state.fitness_history = fit_hist
            st.session_state.avg_fitness_history = avg_hist
            st.session_state.optimized_fitness = opt_fitness
            progress_bar.empty()
            st.rerun()

    # ---- KPI PANEL ----
    active_schedule = (st.session_state.optimized_schedule
                       if st.session_state.optimized_schedule
                       else st.session_state.schedule)

    if active_schedule:
        fatigue = calculate_fatigue(active_schedule, traffic_category, available)
        high_fatigue = sum(1 for s in fatigue.values() if get_fatigue_level(s)[0] == "High")
        shifts_def = SHIFTS[traffic_category]
        night_shifts = sum(1 for k, v in active_schedule.items()
                         if v not in [None, "OFF"] and v in shifts_def
                         and shifts_def[v]["type"] == "malam")

        # System status
        if high_fatigue == 0:
            sys_status = "STABLE"
            status_class = "status-stable"
            status_color = "#00e676"
        elif high_fatigue <= 2:
            sys_status = "WARNING"
            status_class = "status-warning"
            status_color = "#ffc107"
        else:
            sys_status = "CRITICAL"
            status_class = "status-critical"
            status_color = "#ff1744"

        # Status bar
        st.markdown(f"""
        <div class="status-panel {status_class}">
            <span style="font-family:'Share Tech Mono',monospace; color:{status_color}; font-size:0.9rem;">
                ● SYSTEM STATUS: {sys_status}
            </span>
            <span style="float:right; font-family:'Share Tech Mono',monospace; color:#546e7a; font-size:0.75rem;">
                TRAFFIC: {traffic_category} | MODE: {"OPTIMIZED" if st.session_state.optimized_schedule else "INITIAL"}
            </span>
        </div>
        """, unsafe_allow_html=True)

        # KPI Metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("👥 Total Active Personnel", len(available),
                      delta=f"-{len(EMPLOYEES) - len(available)} unavailable")
        with col2:
            st.metric("⚠️ High Fatigue Personnel", high_fatigue,
                      delta=f"of {len(available)}", delta_color="inverse")
        with col3:
            st.metric("🌙 Night Shifts Assigned", night_shifts)
        with col4:
            if st.session_state.optimized_fitness:
                improvement = st.session_state.initial_fitness - st.session_state.optimized_fitness
                pct = (improvement / st.session_state.initial_fitness * 100) if st.session_state.initial_fitness else 0
                st.metric("📊 Fitness Score", f"{st.session_state.optimized_fitness:.0f}",
                          delta=f"-{improvement:.0f} ({pct:.1f}%)")
            elif st.session_state.initial_fitness:
                st.metric("📊 Fitness Score", f"{st.session_state.initial_fitness:.0f}",
                          delta="Initial (unoptimized)")
            else:
                st.metric("📊 Fitness Score", "N/A")

        # ---- MAIN TABS ----
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📋 SCHEDULE GRID",
            "📊 FATIGUE ANALYSIS",
            "🔄 OPTIMIZATION RESULT",
            "💡 RECOMMENDATIONS",
            "🤖 AI EXPLANATION"
        ])

        # ========== TAB 1: SCHEDULE GRID ==========
        with tab1:
            st.markdown("### 📋 SCHEDULE GRID — WEEKLY ROSTER")

            df = schedule_to_dataframe(active_schedule, traffic_category, available)

            # Build styled HTML table for control-room look
            def get_shift_cell_style(val):
                if val == "OFF":
                    return "background-color:#1a2332; color:#546e7a;"
                shifts_def_local = SHIFTS[traffic_category]
                if val in shifts_def_local:
                    stype = shifts_def_local[val]["type"]
                    if stype == "pagi":
                        return "background-color:#0d3b1e; color:#00e676;"
                    elif stype == "siang":
                        return "background-color:#3e2723; color:#ffc107;"
                    elif stype == "malam":
                        return "background-color:#3b0a0a; color:#ff5252;"
                return "color:#8892a4;"

            html_table = '<table style="width:100%; border-collapse:collapse; font-family:Share Tech Mono,monospace; font-size:0.85rem;">'
            # Header
            html_table += '<tr>'
            for col in df.columns:
                html_table += (
                    f'<th style="background:#0f1629; color:#00d4ff; padding:10px 8px; '
                    f'font-family:Orbitron,monospace; font-size:0.75rem; letter-spacing:1px; '
                    f'text-transform:uppercase; text-align:center; border-bottom:2px solid #1e3a5f;">{col}</th>'
                )
            html_table += '</tr>'
            # Rows
            for _, row in df.iterrows():
                html_table += '<tr>'
                for col in df.columns:
                    val = row[col]
                    if col == "Pegawai":
                        html_table += (
                            f'<td style="padding:8px 12px; color:#e0e6ed; font-weight:600; '
                            f'border-bottom:1px solid #1e3a5f; text-align:left; white-space:nowrap;">{val}</td>'
                        )
                    else:
                        cell_style = get_shift_cell_style(val)
                        html_table += (
                            f'<td style="padding:8px 12px; text-align:center; font-weight:600; '
                            f'border-bottom:1px solid #1e3a5f; {cell_style}">{val}</td>'
                        )
                html_table += '</tr>'
            html_table += '</table>'

            st.markdown(
                f'<div style="background:#141b2d; border:1px solid #1e3a5f; border-radius:12px; '
                f'padding:16px; overflow-x:auto;">{html_table}</div>',
                unsafe_allow_html=True
            )

            # Legend
            legend_cols = st.columns(4)
            with legend_cols[0]:
                st.markdown(
                    '<span style="color:#00e676; font-family:Share Tech Mono;">🟢 Pagi (Morning)</span>',
                    unsafe_allow_html=True
                )
            with legend_cols[1]:
                st.markdown(
                    '<span style="color:#ffc107; font-family:Share Tech Mono;">🟡 Siang (Afternoon)</span>',
                    unsafe_allow_html=True
                )
            with legend_cols[2]:
                st.markdown(
                    '<span style="color:#ff5252; font-family:Share Tech Mono;">🔴 Malam (Night)</span>',
                    unsafe_allow_html=True
                )
            with legend_cols[3]:
                st.markdown(
                    '<span style="color:#546e7a; font-family:Share Tech Mono;">⚫ OFF (Day Off)</span>',
                    unsafe_allow_html=True
                )

            # Constraint violations
            violations, details = evaluate_hard_constraints(
                active_schedule, traffic_category, available
            )
            if violations > 0:
                with st.expander(f"⚠️ Hard Constraint Violations: {violations}", expanded=False):
                    for d in details[:15]:
                        st.markdown(f"- {d}")
            else:
                st.markdown("""
                <div class="alert-box alert-green">
                    ✅ No hard constraint violations detected. Schedule is compliant.
                </div>
                """, unsafe_allow_html=True)

        # ========== TAB 2: FATIGUE ANALYSIS ==========
        with tab2:
            st.markdown("### 📊 FATIGUE ANALYSIS")

            fatigue_scores = calculate_fatigue(active_schedule, traffic_category, available)

            # Fatigue bar chart
            names = [e["name"] for e in available]
            scores = [fatigue_scores.get(e["id"], 0) for e in available]
            levels = [get_fatigue_level(s)[0] for s in scores]
            colors = [get_fatigue_level(s)[1] for s in scores]

            fig_fatigue = go.Figure()
            fig_fatigue.add_trace(go.Bar(
                x=names, y=scores,
                marker_color=colors,
                text=scores,
                textposition='outside',
                textfont=dict(family="Share Tech Mono", size=12, color="#e0e6ed"),
            ))
            fig_fatigue.add_hline(y=10, line_dash="dash", line_color="#00e676",
                                annotation_text="Low Threshold", annotation_position="top right",
                                annotation_font=dict(color="#00e676", size=10))
            fig_fatigue.add_hline(y=20, line_dash="dash", line_color="#ffc107",
                                annotation_text="Medium Threshold", annotation_position="top right",
                                annotation_font=dict(color="#ffc107", size=10))
            fig_fatigue.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(family="Rajdhani", color="#e0e6ed"),
                xaxis=dict(
                    tickangle=-45, showgrid=False,
                    tickfont=dict(size=10)
                ),
                yaxis=dict(
                    title="Fatigue Score",
                    showgrid=True, gridcolor='rgba(30,58,95,0.5)',
                ),
                margin=dict(l=40, r=20, t=40, b=80),
                height=400,
            )
            st.plotly_chart(fig_fatigue, use_container_width=True)

            # Fatigue table
            st.markdown("#### Fatigue Detail per Pegawai")
            fatigue_rows = []
            for emp in available:
                score = fatigue_scores.get(emp["id"], 0)
                level, color = get_fatigue_level(score)
                work_days = sum(1 for d in range(len(DAYS))
                              if active_schedule.get((emp["id"], d)) not in [None, "OFF"])
                night_count = sum(
                    1 for d in range(len(DAYS))
                    if active_schedule.get((emp["id"], d)) not in [None, "OFF"]
                    and active_schedule.get((emp["id"], d)) in shifts_def
                    and shifts_def[active_schedule.get((emp["id"], d))]["type"] == "malam"
                )
                fatigue_rows.append({
                    "Pegawai": emp["name"],
                    "Fatigue Score": score,
                    "Level": level,
                    "Work Days": work_days,
                    "Night Shifts": night_count,
                    "Status": "🔴 CRITICAL" if level == "High" else
                             ("🟡 WARNING" if level == "Medium" else "🟢 NORMAL"),
                })
            fatigue_df = pd.DataFrame(fatigue_rows)
            st.dataframe(fatigue_df, use_container_width=True, height=400)

            # Shift distribution pie chart
            st.markdown("#### Distribusi Shift")
            dist = get_shift_distribution(active_schedule, traffic_category, available)
            if dist:
                fig_pie = go.Figure(data=[go.Pie(
                    labels=list(dist.keys()),
                    values=list(dist.values()),
                    hole=0.4,
                    marker=dict(colors=[
                        "#00e676" if SHIFTS[traffic_category].get(k, {}).get("type") == "pagi"
                        else "#ffc107" if SHIFTS[traffic_category].get(k, {}).get("type") == "siang"
                        else "#ff5252"
                        for k in dist.keys()
                    ]),
                    textinfo='label+percent',
                    textfont=dict(family="Share Tech Mono", size=11, color="#e0e6ed"),
                )])
                fig_pie.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(family="Rajdhani", color="#e0e6ed"),
                    showlegend=True,
                    legend=dict(font=dict(color="#8892a4")),
                    height=380,
                    margin=dict(l=20, r=20, t=20, b=20),
                )
                st.plotly_chart(fig_pie, use_container_width=True)

        # ========== TAB 3: OPTIMIZATION RESULT ==========
        with tab3:
            st.markdown("### 🔄 OPTIMIZATION RESULT")
            st.markdown("""
            <div class="algo-label">
                🧬 OPTIMIZATION USING HARMONY SEARCH ALGORITHM
            </div>
            """, unsafe_allow_html=True)

            if st.session_state.optimized_schedule and st.session_state.fitness_history:
                # Before vs after comparison
                col_a, col_b = st.columns(2)

                with col_a:
                    st.markdown("#### 📊 Before Optimization")
                    init_fatigue = calculate_fatigue(
                        st.session_state.schedule, traffic_category, available
                    )
                    st.markdown(f"""
                    <div class="info-card">
                        <p style="font-family:Share Tech Mono; color:#ff5252;">
                            Fitness Score: {st.session_state.initial_fitness:.0f}
                        </p>
                        <p style="font-family:Share Tech Mono; color:#8892a4;">
                            Total Fatigue: {sum(init_fatigue.values())}
                        </p>
                        <p style="font-family:Share Tech Mono; color:#8892a4;">
                            Max Fatigue: {max(init_fatigue.values())}
                        </p>
                        <p style="font-family:Share Tech Mono; color:#8892a4;">
                            Hard Violations: {evaluate_hard_constraints(st.session_state.schedule, traffic_category, available)[0]}
                        </p>
                    </div>
                    """, unsafe_allow_html=True)

                    df_before = schedule_to_dataframe(
                        st.session_state.schedule, traffic_category, available
                    )
                    st.dataframe(df_before, use_container_width=True, height=300)

                with col_b:
                    st.markdown("#### ✅ After Optimization")
                    opt_fatigue = calculate_fatigue(
                        st.session_state.optimized_schedule, traffic_category, available
                    )
                    st.markdown(f"""
                    <div class="info-card" style="border-color: #00e676;">
                        <p style="font-family:Share Tech Mono; color:#00e676;">
                            Fitness Score: {st.session_state.optimized_fitness:.0f}
                        </p>
                        <p style="font-family:Share Tech Mono; color:#8892a4;">
                            Total Fatigue: {sum(opt_fatigue.values())}
                        </p>
                        <p style="font-family:Share Tech Mono; color:#8892a4;">
                            Max Fatigue: {max(opt_fatigue.values())}
                        </p>
                        <p style="font-family:Share Tech Mono; color:#8892a4;">
                            Hard Violations: {evaluate_hard_constraints(st.session_state.optimized_schedule, traffic_category, available)[0]}
                        </p>
                    </div>
                    """, unsafe_allow_html=True)

                    df_after = schedule_to_dataframe(
                        st.session_state.optimized_schedule, traffic_category, available
                    )
                    st.dataframe(df_after, use_container_width=True, height=300)

                # Improvement summary
                improvement = st.session_state.initial_fitness - st.session_state.optimized_fitness
                pct = (improvement / st.session_state.initial_fitness * 100) if st.session_state.initial_fitness else 0
                fatigue_reduction = sum(init_fatigue.values()) - sum(opt_fatigue.values())

                imp_col1, imp_col2, imp_col3 = st.columns(3)
                with imp_col1:
                    st.metric("Fitness Improvement", f"{improvement:.0f}", f"{pct:.1f}%")
                with imp_col2:
                    st.metric("Fatigue Reduction", f"{fatigue_reduction}",
                              f"Total: {sum(opt_fatigue.values())}")
                with imp_col3:
                    v_before = evaluate_hard_constraints(st.session_state.schedule, traffic_category, available)[0]
                    v_after = evaluate_hard_constraints(st.session_state.optimized_schedule, traffic_category, available)[0]
                    st.metric("Violations Fixed", f"{v_before - v_after}",
                              f"Remaining: {v_after}")

                # Convergence chart
                st.markdown("#### 📈 Convergence Graph")
                fig_conv = go.Figure()
                fig_conv.add_trace(go.Scatter(
                    y=st.session_state.fitness_history,
                    mode='lines',
                    name='Best Fitness',
                    line=dict(color='#00d4ff', width=2),
                ))
                fig_conv.add_trace(go.Scatter(
                    y=st.session_state.avg_fitness_history,
                    mode='lines',
                    name='Average Fitness',
                    line=dict(color='#ffc107', width=1, dash='dot'),
                ))
                fig_conv.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(family="Rajdhani", color="#e0e6ed"),
                    xaxis=dict(title="Iteration", showgrid=True, gridcolor='rgba(30,58,95,0.3)'),
                    yaxis=dict(title="Fitness (lower = better)", showgrid=True, gridcolor='rgba(30,58,95,0.3)'),
                    legend=dict(font=dict(color="#8892a4")),
                    height=350,
                    margin=dict(l=40, r=20, t=20, b=40),
                )
                st.plotly_chart(fig_conv, use_container_width=True)

                # Before/after fatigue comparison
                st.markdown("#### 📊 Fatigue Comparison (Before vs After)")
                comp_names = [e["name"] for e in available]
                before_scores = [init_fatigue.get(e["id"], 0) for e in available]
                after_scores = [opt_fatigue.get(e["id"], 0) for e in available]

                fig_comp = go.Figure()
                fig_comp.add_trace(go.Bar(
                    x=comp_names, y=before_scores, name="Before",
                    marker_color="rgba(255,82,82,0.7)",
                    text=before_scores, textposition='outside',
                    textfont=dict(size=10, color="#ff5252"),
                ))
                fig_comp.add_trace(go.Bar(
                    x=comp_names, y=after_scores, name="After",
                    marker_color="rgba(0,230,118,0.7)",
                    text=after_scores, textposition='outside',
                    textfont=dict(size=10, color="#00e676"),
                ))
                fig_comp.update_layout(
                    barmode='group',
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(family="Rajdhani", color="#e0e6ed"),
                    xaxis=dict(tickangle=-45, showgrid=False, tickfont=dict(size=10)),
                    yaxis=dict(title="Fatigue Score", showgrid=True, gridcolor='rgba(30,58,95,0.3)'),
                    legend=dict(font=dict(color="#8892a4")),
                    height=380,
                    margin=dict(l=40, r=20, t=20, b=80),
                )
                st.plotly_chart(fig_comp, use_container_width=True)

            else:
                st.info("🔄 Jalankan optimasi untuk melihat perbandingan jadwal sebelum dan sesudah.")

        # ========== TAB 4: RECOMMENDATIONS ==========
        with tab4:
            st.markdown("### 💡 RECOMMENDATIONS & ALERTS")

            fatigue_scores = calculate_fatigue(active_schedule, traffic_category, available)
            recs = generate_recommendations(
                fatigue_scores, active_schedule, traffic_category, available
            )

            # Alert panel
            overall_fatigue = np.mean(list(fatigue_scores.values()))
            if overall_fatigue <= 8:
                fatigue_status = "LOW"
                fatigue_color = "#00e676"
            elif overall_fatigue <= 15:
                fatigue_status = "MEDIUM"
                fatigue_color = "#ffc107"
            else:
                fatigue_status = "HIGH"
                fatigue_color = "#ff1744"

            st.markdown(f"""
            <div class="status-panel" style="border-left: 4px solid {fatigue_color};">
                <span style="font-family:'Share Tech Mono',monospace; color:{fatigue_color}; font-size:0.9rem;">
                    ● FATIGUE LEVEL: {fatigue_status}
                </span>
                <span style="float:right; font-family:'Share Tech Mono',monospace; color:#546e7a; font-size:0.75rem;">
                    AVG SCORE: {overall_fatigue:.1f}
                </span>
            </div>
            """, unsafe_allow_html=True)

            for rec in recs:
                if rec["type"] == "critical":
                    css_class = "alert-red"
                elif rec["type"] == "warning":
                    css_class = "alert-yellow"
                else:
                    css_class = "alert-green"

                st.markdown(f"""
                <div class="alert-box {css_class}">
                    {rec['icon']} {rec['message']}
                </div>
                """, unsafe_allow_html=True)

            # Overworked staff highlight
            st.markdown("#### 🔍 Overworked Staff Highlight")
            overworked = []
            for emp in available:
                emp_id = emp["id"]
                work_days = sum(1 for d in range(len(DAYS))
                              if active_schedule.get((emp_id, d)) not in [None, "OFF"])
                score = fatigue_scores.get(emp_id, 0)
                if work_days >= 6 or score >= 16:
                    overworked.append({
                        "Pegawai": emp["name"],
                        "Work Days": work_days,
                        "Fatigue Score": score,
                        "Status": "🔴 OVERWORKED" if score >= 15 else "🟡 AT RISK"
                    })

            if overworked:
                ow_df = pd.DataFrame(overworked)
                st.dataframe(ow_df, use_container_width=True)
            else:
                st.markdown("""
                <div class="alert-box alert-green">
                    ✅ Tidak ada pegawai yang overworked. Distribusi beban kerja merata.
                </div>
                """, unsafe_allow_html=True)

        # ========== TAB 5: AI EXPLANATION ==========
        with tab5:
            st.markdown("### 🤖 AI FATIGUE ANALYSIS")
            st.markdown("""
            <div class="info-card">
                <p style="font-family:Share Tech Mono; color:#00d4ff; font-size:0.85rem; letter-spacing:1px;">
                    AIRNAV INTELLIGENT FATIGUE DETECTION SYSTEM v2.1
                </p>
                <p style="font-family:Rajdhani; color:#8892a4; font-size:0.85rem;">
                    Analisis berbasis AI untuk mengidentifikasi penyebab kelelahan pegawai ATC
                    dan memberikan rekomendasi penanganan.
                </p>
            </div>
            """, unsafe_allow_html=True)

            fatigue_scores = calculate_fatigue(active_schedule, traffic_category, available)
            explanations = generate_ai_explanation(
                fatigue_scores, active_schedule, traffic_category, available
            )

            if explanations:
                for exp in explanations:
                    st.markdown(f"""
                    <div class="alert-box alert-yellow" style="margin:10px 0;">
                        🧠 {exp}
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.markdown("""
                <div class="alert-box alert-green">
                    ✅ Tidak ada anomali fatigue terdeteksi. Semua pegawai dalam batas aman.
                </div>
                """, unsafe_allow_html=True)

            # Additional insights
            st.markdown("#### 📋 Fatigue Factor Breakdown")

            st.markdown("""
            <div class="info-card">
                <p style="font-family:Rajdhani; color:#e0e6ed; font-weight:600;">FATIGUE SCORING MODEL:</p>
                <table style="width:100%; font-family:Share Tech Mono; color:#8892a4; font-size:0.85rem;">
                    <tr><td style="padding:5px;">🌅 Shift Pagi</td><td style="color:#00e676;">+1 point</td></tr>
                    <tr><td style="padding:5px;">☀️ Shift Siang</td><td style="color:#ffc107;">+2 points</td></tr>
                    <tr><td style="padding:5px;">🌙 Shift Malam</td><td style="color:#ff5252;">+3 points</td></tr>
                    <tr><td style="padding:5px;">📊 Kerja Berturut-turut</td><td style="color:#ff9100;">+2 points/day</td></tr>
                </table>
                <hr style="border-color:#1e3a5f; margin:10px 0;">
                <p style="font-family:Rajdhani; color:#e0e6ed; font-weight:600;">THRESHOLD:</p>
                <table style="width:100%; font-family:Share Tech Mono; color:#8892a4; font-size:0.85rem;">
                    <tr><td style="padding:5px;">🟢 Low</td><td style="color:#00e676;">≤ 10 points</td></tr>
                    <tr><td style="padding:5px;">🟡 Medium</td><td style="color:#ffc107;">11 – 20 points</td></tr>
                    <tr><td style="padding:5px;">🔴 High</td><td style="color:#ff1744;">> 20 points</td></tr>
                </table>
            </div>
            """, unsafe_allow_html=True)

            # Harmony Search Algorithm explanation
            st.markdown("#### 🧬 Harmony Search Algorithm — How It Works")
            st.markdown("""
            <div class="info-card">
                <p style="font-family:Rajdhani; color:#e0e6ed; line-height:1.8; font-size:0.9rem;">
                    <strong style="color:#00d4ff;">1. Inisialisasi Harmony Memory:</strong>
                    Menghasilkan populasi awal jadwal acak (harmony) yang memenuhi struktur dasar.<br>
                    <strong style="color:#00d4ff;">2. Improvisation (Pembuatan Harmony Baru):</strong>
                    Setiap variabel (assignment shift) dipilih berdasarkan:
                    <br>&nbsp;&nbsp;• Memory Consideration (HMCR): mengambil dari harmony yang ada
                    <br>&nbsp;&nbsp;• Pitch Adjustment (PAR): modifikasi kecil untuk eksplorasi
                    <br>&nbsp;&nbsp;• Random Selection: eksplorasi solusi baru
                    <br>
                    <strong style="color:#00d4ff;">3. Evaluasi Fitness:</strong>
                    Setiap jadwal dievaluasi berdasarkan hard constraints, soft constraints, dan fatigue score.<br>
                    <strong style="color:#00d4ff;">4. Update Memory:</strong>
                    Jika harmony baru lebih baik dari yang terburuk di memory, dilakukan penggantian.<br>
                    <strong style="color:#00d4ff;">5. Iterasi:</strong>
                    Proses diulang hingga konvergensi atau batas iterasi tercapai.
                </p>
            </div>
            """, unsafe_allow_html=True)

    else:
        # ---- WELCOME SCREEN ----
        st.markdown("""
        <div style="text-align:center; padding:60px 20px;">
            <p style="font-size:4rem; margin-bottom:10px;">✈️</p>
            <p style="font-family:'Orbitron',monospace; font-size:1.3rem; color:#00d4ff;
                      letter-spacing:3px; margin-bottom:16px;">
                WELCOME TO ATC SCHEDULING SYSTEM
            </p>
            <p style="font-family:'Rajdhani',sans-serif; font-size:1rem; color:#8892a4;
                      max-width:600px; margin:0 auto; line-height:1.8;">
                Sistem optimasi penjadwalan pegawai Air Traffic Controller menggunakan
                <strong style="color:#00d4ff;">Harmony Search Algorithm</strong>
                untuk menghasilkan jadwal kerja optimal dengan mempertimbangkan
                fatigue management dan constraint operasional.
            </p>
            <div style="margin-top:30px; padding:16px; background:#141b2d;
                        border:1px solid #1e3a5f; border-radius:12px;
                        max-width:500px; margin-left:auto; margin-right:auto;">
                <p style="font-family:'Share Tech Mono',monospace; color:#546e7a; font-size:0.85rem;">
                    Langkah 1: Pilih Traffic Category pada sidebar<br>
                    Langkah 2: Klik "Generate Schedule"<br>
                    Langkah 3: Klik "Run Optimization"
                </p>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # ---- FOOTER ----
    st.markdown("---")
    st.markdown(f"""
    <div style="text-align:center; padding:12px;">
        <p class="timestamp">
            AIRNAV ATC SCHEDULING SYSTEM v1.0 | {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
        </p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
