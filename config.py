"""
Configuration — strictly based on COMPUTING AIRnav.pdf
"""
import calendar
from datetime import datetime

# ============================================================
# SHIFT DEFINITIONS (PDF Page 3 - Kategori Fatigue Existing)
# ============================================================
SHIFTS = {
    "HIGH": {
        "Pt1": {"label": "Pagi 1", "type": "pagi", "start": 6, "end": 12, "hours": 6},
        "Pt2": {"label": "Pagi 2", "type": "pagi", "start": 8, "end": 14, "hours": 6},
        "St1": {"label": "Siang 1", "type": "siang", "start": 14, "end": 18.5, "hours": 4.5},
        "St2": {"label": "Siang 2", "type": "siang", "start": 15.5, "end": 20, "hours": 4.5},
        "Mt1": {"label": "Malam 1", "type": "malam", "start": 20, "end": 28, "hours": 8},
        "Mt2": {"label": "Malam 2", "type": "malam", "start": 22, "end": 30, "hours": 8},
    },
    "MEDIUM": {
        "PA": {"label": "Pagi", "type": "pagi", "start": 6, "end": 12, "hours": 6},
        "SA": {"label": "Siang", "type": "siang", "start": 12, "end": 18, "hours": 6},
        "MA": {"label": "Malam", "type": "malam", "start": 18, "end": 23, "hours": 5},
    },
    "LOW": {
        "P": {"label": "Pagi", "type": "pagi", "start": 6.5, "end": 13, "hours": 6.5},
        "S": {"label": "Siang", "type": "siang", "start": 13, "end": 19, "hours": 6},
    },
}

# Non-duty codes (PDF Page 4-7)
NON_DUTY = {
    "L": "Libur",
    "CT": "Cuti Tahunan",
    "DK": "Diklat",
    "SK": "Sakit",
    "CAP": "Cuti Alasan Penting",
}

# ============================================================
# HARD CONSTRAINTS (PDF Page 1-2, Fatigue Management 2025-2029)
# ============================================================
CONSTRAINTS = {
    "HIGH": {
        "max_shift_hours": 8,         # Rule 1a
        "max_night_hours": 10,        # Rule 1c
        "max_consecutive_days": 5,    # Rule 2a
        "min_rest_after_consec": 48,  # Rule 6a (hours)
        "max_weekly_hours": 40,       # Rule 3a
        "max_control_hours": 2,       # Rule 4a
        "control_rest_min": 30,       # Rule 4a (minutes)
    },
    "MEDIUM": {
        "max_shift_hours": 12,        # Rule 1b
        "max_night_hours": 10,        # Rule 1c
        "max_consecutive_days": 6,    # Rule 2c
        "min_rest_after_consec": 60,  # Rule 6b (hours)
        "max_weekly_hours": 60,       # Rule 3b
        "max_control_hours": 3,       # Rule 4c
        "control_rest_min": 45,       # Rule 4c (minutes)
    },
    "LOW": {
        "max_shift_hours": 12,        # Rule 1b
        "max_night_hours": 10,        # Rule 1c
        "max_consecutive_days": 6,    # Rule 2c
        "min_rest_after_consec": 60,  # Rule 6b (hours)
        "max_weekly_hours": 60,       # Rule 3b
        "max_control_hours": 4,       # Rule 4b
        "control_rest_min": 60,       # Rule 4b (minutes)
    },
}

# Universal (PDF Page 2)
MIN_REST_BETWEEN_SHIFTS = 11   # Rule 5 (hours)
NIGHT_REST_1 = 30              # Rule 7b (hours after 1 night)
NIGHT_REST_2 = 54              # Rule 7c (hours after 2 nights)
MAX_NIGHT_CONSECUTIVE = 2      # Rule 7

# Pengurang Hari Kerja (PDF Page 7 Section G)
LEAVE_TYPES = ["CT", "DK", "SK", "CAP"]

# Sectors (PDF Page 8-12)
SECTORS = ["TWR", "APP"]

HARI = ["SEN", "SEL", "RAB", "KAM", "JUM", "SAB", "MIN"]

def get_month_info(year, month):
    """Return days count and info for a given month."""
    num_days = calendar.monthrange(year, month)[1]
    days = []
    for d in range(1, num_days + 1):
        dow = datetime(year, month, d).weekday()
        days.append({"date": d, "day": HARI[dow], "is_weekend": dow >= 5})
    return num_days, days

# HSA Parameters
HSA = {"hms": 20, "hmcr": 0.88, "par": 0.35, "max_iter": 300}
