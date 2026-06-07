"""
Scheduling Engine V2.1 — Rule-Based + Probabilistic + Harmony Search
Fixed: night rest enforcement, weekly hours, improved rule-based generator.
"""
import random
import copy
import numpy as np
from config import (
    SHIFTS, CONSTRAINTS, NON_DUTY,
    MIN_REST_BETWEEN_SHIFTS, NIGHT_REST_1, NIGHT_REST_2,
    MAX_NIGHT_CONSECUTIVE, HSA
)


# ============================================================
# HELPER: Weekly hours calculation
# ============================================================
def get_weekly_hours(schedule, traffic, emp_id, num_days):
    """Calculate hours worked per week for an employee."""
    shifts_def = SHIFTS[traffic]
    weekly = []
    week_hours = 0
    for d in range(num_days):
        val = schedule.get((emp_id, d))
        if val and val in shifts_def:
            week_hours += shifts_def[val]["hours"]
        if (d + 1) % 7 == 0 or d == num_days - 1:
            weekly.append(week_hours)
            week_hours = 0
    return weekly


# ============================================================
# CONSTRAINT EVALUATION — Full compliance with PDF
# ============================================================
def evaluate_hard_constraints(schedule, traffic, employees, num_days):
    """Evaluate hard constraint violations. Based on Fatigue Management 2025-2029."""
    shifts_def = SHIFTS[traffic]
    cons = CONSTRAINTS[traffic]
    violations = 0

    for emp in employees:
        eid = emp["id"]
        consecutive = 0
        night_streak = 0
        rest_days_needed = 0  # Days of rest still required

        for d in range(num_days):
            val = schedule.get((eid, d))
            is_working = val and val in shifts_def

            if is_working:
                info = shifts_def[val]

                # Rule: Must rest N days after night shifts
                if rest_days_needed > 0:
                    violations += 1

                consecutive += 1

                # Rule 2: Max consecutive work days
                if consecutive > cons["max_consecutive_days"]:
                    violations += 1

                # Night shift rules
                if info["type"] == "malam":
                    night_streak += 1
                    # Rule 7a: Max 2 consecutive nights
                    if night_streak > MAX_NIGHT_CONSECUTIVE:
                        violations += 1
                else:
                    # Transitioning from night → non-night without rest day
                    if night_streak >= 1:
                        violations += 1  # Should have had at least 1 off day
                    night_streak = 0

                rest_days_needed = 0
            else:
                # OFF / Leave day
                if rest_days_needed > 0:
                    rest_days_needed -= 1

                # Set rest requirement based on night streak ending
                if night_streak == 1:
                    rest_days_needed = 0  # 1 off day = ~24h (≈ 30h with shift boundary)
                elif night_streak >= 2:
                    rest_days_needed = 1  # Need 2 off days total for 54h rest

                consecutive = 0
                night_streak = 0

        # Rule 3: Weekly hours
        weekly = get_weekly_hours(schedule, traffic, eid, num_days)
        for wh in weekly:
            if wh > cons["max_weekly_hours"]:
                violations += 1

    return violations

def get_violation_details(schedule, traffic, employees, num_days):
    shifts_def = SHIFTS[traffic]
    cons = CONSTRAINTS[traffic]
    details = []

    for emp in employees:
        eid = emp["id"]
        initial = emp.get("initial", "-")
        sector = emp.get("sector", "-")

        consecutive = 0
        night_streak = 0
        rest_days_needed = 0

        for d in range(num_days):
            day = d + 1
            val = schedule.get((eid, d))
            is_working = val and val in shifts_def

            if is_working:
                info = shifts_def[val]

                if rest_days_needed > 0:
                    details.append({
                        "ID": eid,
                        "Initial": initial,
                        "Sector": sector,
                        "Day": day,
                        "Shift": val,
                        "Violation": "Pegawai masih membutuhkan rest day setelah shift malam"
                    })

                consecutive += 1

                if consecutive > cons["max_consecutive_days"]:
                    details.append({
                        "ID": eid,
                        "Initial": initial,
                        "Sector": sector,
                        "Day": day,
                        "Shift": val,
                        "Violation": f"Kerja berturut-turut melebihi batas {cons['max_consecutive_days']} hari"
                    })

                if info["type"] == "malam":
                    night_streak += 1
                    if night_streak > MAX_NIGHT_CONSECUTIVE:
                        details.append({
                            "ID": eid,
                            "Initial": initial,
                            "Sector": sector,
                            "Day": day,
                            "Shift": val,
                            "Violation": "Shift malam berturut-turut melebihi batas"
                        })
                else:
                    if night_streak >= 1:
                        details.append({
                            "ID": eid,
                            "Initial": initial,
                            "Sector": sector,
                            "Day": day,
                            "Shift": val,
                            "Violation": "Masuk kerja setelah shift malam tanpa rest day"
                        })
                    night_streak = 0

                rest_days_needed = 0

            else:
                if rest_days_needed > 0:
                    rest_days_needed -= 1

                if night_streak == 1:
                    rest_days_needed = 0
                elif night_streak >= 2:
                    rest_days_needed = 1

                consecutive = 0
                night_streak = 0

        weekly = get_weekly_hours(schedule, traffic, eid, num_days)
        for i, wh in enumerate(weekly, start=1):
            if wh > cons["max_weekly_hours"]:
                details.append({
                    "ID": eid,
                    "Initial": initial,
                    "Sector": sector,
                    "Day": f"Minggu {i}",
                    "Shift": "-",
                    "Violation": f"Jam kerja mingguan {wh} jam, melebihi batas {cons['max_weekly_hours']} jam"
                })

    return details
# ============================================================
# FATIGUE CALCULATION — Calibrated for 30-day schedules
# ============================================================
def calculate_fatigue(schedule, traffic, employees, num_days):
    """Calculate fatigue score per employee."""
    shifts_def = SHIFTS[traffic]
    scores = {}

    for emp in employees:
        eid = emp["id"]
        score = 0
        consecutive = 0
        night_streak = 0

        for d in range(num_days):
            val = schedule.get((eid, d))
            if val and val in shifts_def:
                info = shifts_def[val]
                # Base fatigue by shift type
                if info["type"] == "pagi":
                    score += 1
                elif info["type"] == "siang":
                    score += 1.5
                elif info["type"] == "malam":
                    score += 2.5
                    night_streak += 1
                    if night_streak >= 2:
                        score += 1.5  # Extra fatigue for consecutive nights

                if info["type"] != "malam":
                    night_streak = 0

                consecutive += 1
                if consecutive > 3:
                    score += 1  # Fatigue from working many days in a row
            else:
                consecutive = 0
                night_streak = 0
                if score > 0:
                    score -= 0.3  # Recovery from rest

        scores[eid] = max(0, round(score, 1))
    return scores


# ============================================================
# FITNESS FUNCTION
# ============================================================
def fitness_function(schedule, traffic, employees, num_days):
    """Evaluate schedule fitness. Lower = better."""
    violations = evaluate_hard_constraints(schedule, traffic, employees, num_days)
    fatigue = calculate_fatigue(schedule, traffic, employees, num_days)
    total_fatigue = sum(fatigue.values())
    max_fatigue = max(fatigue.values()) if fatigue else 0
    fat_var = np.var(list(fatigue.values())) if fatigue else 0

    shifts_def = SHIFTS[traffic]
    shift_names = list(shifts_def.keys())

    # Workload variance — should be even
    counts = {}
    for emp in employees:
        c = sum(1 for d in range(num_days) if schedule.get((emp["id"], d)) in shifts_def)
        counts[emp["id"]] = c
    wl_var = np.var(list(counts.values())) if counts else 0

    # Coverage penalty (sampled for performance)
    cov_penalty = 0
    sample_days = range(0, num_days, max(1, num_days // 10))
    for d in sample_days:
        for sn in shift_names:
            has = any(schedule.get((e["id"], d)) == sn for e in employees)
            if not has:
                cov_penalty += 5

    return (
        violations * 500 +
        total_fatigue * 2 +
        max_fatigue * 10 +
        fat_var * 5 +
        wl_var * 3 +
        cov_penalty
    )


# ============================================================
# RANDOM GENERATOR — Purely random (will have violations)
# ============================================================
def random_schedule(traffic, employees, num_days, leave_map):
    """Generate purely random schedule. Will have many violations — that's intentional."""
    shifts_def = SHIFTS[traffic]
    shift_names = list(shifts_def.keys())
    options = shift_names + ["L"]
    schedule = {}

    for emp in employees:
        eid = emp["id"]
        for d in range(num_days):
            if (eid, d) in leave_map:
                schedule[(eid, d)] = leave_map[(eid, d)]
            else:
                # 75% chance work, 25% chance OFF
                if random.random() < 0.75:
                    schedule[(eid, d)] = random.choice(shift_names)
                else:
                    schedule[(eid, d)] = "L"
    return schedule


# ============================================================
# RULE-BASED GENERATOR V2 — Constraint-aware (used by HSA internally)
# ============================================================
def rule_based_schedule(traffic, employees, num_days, leave_map):
    """Generate constraint-compliant initial schedule."""
    shifts_def = SHIFTS[traffic]
    shift_names = list(shifts_def.keys())
    non_night = [s for s in shift_names if shifts_def[s]["type"] != "malam"]
    night_shifts = [s for s in shift_names if shifts_def[s]["type"] == "malam"]
    max_consec = CONSTRAINTS[traffic]["max_consecutive_days"]
    max_weekly = CONSTRAINTS[traffic]["max_weekly_hours"]
    schedule = {}

    # Per-employee state tracking
    state = {}
    for e in employees:
        state[e["id"]] = {
            "consec": 0,         # Consecutive work days
            "night_streak": 0,   # Consecutive night shifts
            "rest_needed": 0,    # Mandatory rest days remaining
            "week_hours": 0,     # Hours this week
            "total_nights": 0,   # Total night shifts this month
        }

    for d in range(num_days):
        # Reset weekly hours every 7 days
        if d > 0 and d % 7 == 0:
            for eid in state:
                state[eid]["week_hours"] = 0

        # Phase 1: Assign leave
        for emp in employees:
            eid = emp["id"]
            if (eid, d) in leave_map:
                schedule[(eid, d)] = leave_map[(eid, d)]
                state[eid]["consec"] = 0
                state[eid]["night_streak"] = 0
                if state[eid]["rest_needed"] > 0:
                    state[eid]["rest_needed"] -= 1

        # Phase 2: Mandatory rest
        for emp in employees:
            eid = emp["id"]
            if (eid, d) in schedule:
                continue  # Already has leave

            s = state[eid]
            must_rest = False

            # Must rest after night shifts (CRITICAL: check night_streak first)
            if s["night_streak"] >= 1:
                must_rest = True  # Always rest at least 1 day after any night shift

            # Must rest if still owed rest days
            if s["rest_needed"] > 0:
                must_rest = True

            # Must rest after max consecutive days
            if s["consec"] >= max_consec:
                must_rest = True

            # Must rest if weekly hours exceeded
            if s["week_hours"] >= max_weekly:
                must_rest = True

            if must_rest:
                schedule[(eid, d)] = "L"
                # Set rest requirement based on ending night streak
                if s["night_streak"] == 1:
                    s["rest_needed"] = 0  # 1 day off = ~30h rest (OK)
                elif s["night_streak"] >= 2:
                    s["rest_needed"] = 1  # Need 1 MORE day off (total 2 for 54h)
                elif s["rest_needed"] > 0:
                    s["rest_needed"] -= 1
                s["consec"] = 0
                s["night_streak"] = 0

        # Phase 3: Assign shifts to remaining
        available = [e for e in employees if (e["id"], d) not in schedule]
        random.shuffle(available)
        assigned = set()

        # Ensure coverage: at least 1 person per shift
        for sn in shift_names:
            info = shifts_def[sn]
            target = max(1, len(employees) // (len(shift_names) + 2))

            for emp in available:
                eid = emp["id"]
                if eid in assigned:
                    continue

                s = state[eid]
                hours = info["hours"]

                # Skip if would exceed weekly hours
                if s["week_hours"] + hours > max_weekly:
                    continue

                # Skip night if already had 2 consecutive
                if info["type"] == "malam" and s["night_streak"] >= MAX_NIGHT_CONSECUTIVE:
                    continue

                # Cap total night shifts per month (~12% of days)
                if info["type"] == "malam" and s["total_nights"] > num_days * 0.12:
                    continue

                schedule[(eid, d)] = sn
                assigned.add(eid)
                s["consec"] += 1
                s["week_hours"] += hours

                if info["type"] == "malam":
                    s["night_streak"] += 1
                    s["total_nights"] += 1
                else:
                    s["night_streak"] = 0

                count = sum(1 for e in assigned if schedule.get((e, d)) == sn)
                if count >= target:
                    break

        # Phase 4: Remaining unassigned → OFF or light shift
        for emp in available:
            eid = emp["id"]
            if eid not in assigned:
                s = state[eid]

                # MUST give OFF if night_streak > 0 (safety net)
                if s["night_streak"] >= 1:
                    schedule[(eid, d)] = "L"
                    if s["night_streak"] >= 2:
                        s["rest_needed"] = 1
                    s["consec"] = 0
                    s["night_streak"] = 0
                # Give OFF if worked enough or random
                elif s["consec"] >= max_consec - 1 or random.random() < 0.28:
                    schedule[(eid, d)] = "L"
                    s["consec"] = 0
                else:
                    sn = random.choice(non_night) if non_night else shift_names[0]
                    hours = shifts_def[sn]["hours"]
                    if s["week_hours"] + hours <= max_weekly:
                        schedule[(eid, d)] = sn
                        s["consec"] += 1
                        s["week_hours"] += hours
                    else:
                        schedule[(eid, d)] = "L"
                        s["consec"] = 0

    return schedule


# ============================================================
# HARMONY SEARCH (Algorithm 2 — mandatory per PDF)
# ============================================================
def harmony_search(traffic, employees, num_days, leave_map,
                   initial_schedule=None, progress_callback=None,
                   hms=None, hmcr=None, par=None, max_iter=None):
    """Harmony Search Algorithm for schedule optimization."""
    hms = hms or HSA["hms"]
    hmcr = hmcr or HSA["hmcr"]
    par = par or HSA["par"]
    max_iter = max_iter or HSA["max_iter"]

    # Adaptive iteration cap for large employee counts
    if len(employees) > 50:
        max_iter = min(max_iter, 100)
    if len(employees) > 200:
        max_iter = min(max_iter, 50)

    shifts_def = SHIFTS[traffic]
    shift_names = list(shifts_def.keys())
    options = shift_names + ["L"]

    # Initialize harmony memory with rule-based schedules
    memory = []
    if initial_schedule:
        fit = fitness_function(initial_schedule, traffic, employees, num_days)
        memory.append((copy.deepcopy(initial_schedule), fit))

    while len(memory) < hms:
        s = rule_based_schedule(traffic, employees, num_days, leave_map)
        f = fitness_function(s, traffic, employees, num_days)
        memory.append((s, f))

    memory.sort(key=lambda x: x[1])
    best_hist, avg_hist = [], []

    for it in range(max_iter):
        new = {}
        for emp in employees:
            eid = emp["id"]
            for d in range(num_days):
                if (eid, d) in leave_map:
                    new[(eid, d)] = leave_map[(eid, d)]
                    continue

                if random.random() < hmcr:
                    # Pick from memory
                    idx = random.randint(0, hms - 1)
                    val = memory[idx][0].get((eid, d), "L")
                    if random.random() < par:
                        # Pitch adjustment
                        if val in shift_names:
                            i = shift_names.index(val)
                            delta = random.choice([-1, 1])
                            ni = max(0, min(len(shift_names) - 1, i + delta))
                            val = shift_names[ni]
                        else:
                            val = random.choice(options)
                    new[(eid, d)] = val
                else:
                    new[(eid, d)] = random.choice(options)

        nf = fitness_function(new, traffic, employees, num_days)
        if nf < memory[-1][1]:
            memory[-1] = (new, nf)
            memory.sort(key=lambda x: x[1])

        best_hist.append(memory[0][1])
        avg_hist.append(np.mean([m[1] for m in memory]))

        if progress_callback:
            progress_callback(it, max_iter, memory[0][1])

    return memory[0][0], memory[0][1], best_hist, avg_hist
