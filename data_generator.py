"""
Data Generator — Random employees, leave, training, sick days
All dummy data generated randomly each time (not fixed).
"""
import random
import string
from config import SECTORS

def generate_initials(count, seed=None):
    """Generate unique 2-3 letter initials like in PDF (BM, AX, WW, LX, RI, JI, etc.)."""
    if seed is not None:
        random.seed(seed)
    used = set()
    initials = []
    letters = string.ascii_uppercase
    while len(initials) < count:
        length = random.choice([2, 2, 2, 3])  # mostly 2-letter
        ini = ''.join(random.choices(letters, k=length))
        if ini not in used:
            used.add(ini)
            initials.append(ini)
    return initials

def generate_employees(count=1000, seed=None):
    """Generate random employee list with unique IDs and initials."""
    if seed is not None:
        random.seed(seed)
    initials = generate_initials(count, seed)
    employees = []
    for i in range(count):
        emp = {
            "id": f"ATC-{i+1:04d}",
            "initial": initials[i],
            "sector": random.choice(SECTORS),
            "no": i + 1,
        }
        employees.append(emp)
    return employees

def generate_leave_schedule(employees, num_days, seed=None):
    """
    Generate random cuti/diklat/sakit for each employee.
    Rules:
    - Cuti Tahunan: 0-5 days per month, not clustered
    - Diklat: 0-5 days, consecutive block
    - Sakit: 0-3 days, low probability (~10%)
    - Max 8% staff on leave on same day
    - No overlap between leave types
    """
    if seed is not None:
        random.seed(seed)

    leave_map = {}  # (emp_id, day_idx) -> leave_code
    daily_leave_count = [0] * num_days
    max_leave_per_day = max(1, int(len(employees) * 0.08))

    for emp in employees:
        emp_id = emp["id"]
        occupied = set()  # days already assigned

        # --- Cuti Tahunan ---
        num_cuti = random.choices([0, 1, 2, 3, 4, 5], weights=[30, 25, 20, 15, 7, 3])[0]
        cuti_days = []
        attempts = 0
        while len(cuti_days) < num_cuti and attempts < 100:
            d = random.randint(0, num_days - 1)
            if d not in occupied and daily_leave_count[d] < max_leave_per_day:
                # Avoid clustering: no more than 2 consecutive cuti
                if len(cuti_days) > 0 and abs(d - cuti_days[-1]) == 1:
                    if len(cuti_days) > 1 and abs(cuti_days[-1] - cuti_days[-2]) == 1:
                        attempts += 1
                        continue
                cuti_days.append(d)
                occupied.add(d)
                daily_leave_count[d] += 1
            attempts += 1
        for d in cuti_days:
            leave_map[(emp_id, d)] = "CT"

        # --- Diklat (consecutive block) ---
        if random.random() < 0.15:  # 15% chance of training this month
            dk_len = random.randint(2, 5)
            start = random.randint(0, num_days - dk_len)
            can_place = all(
                (start + j) not in occupied and daily_leave_count[start + j] < max_leave_per_day
                for j in range(dk_len)
            )
            if can_place:
                for j in range(dk_len):
                    d = start + j
                    leave_map[(emp_id, d)] = "DK"
                    occupied.add(d)
                    daily_leave_count[d] += 1

        # --- Sakit ---
        if random.random() < 0.10:  # 10% chance
            sk_len = random.randint(1, 3)
            start = random.randint(0, num_days - sk_len)
            can_place = all(
                (start + j) not in occupied and daily_leave_count[start + j] < max_leave_per_day
                for j in range(sk_len)
            )
            if can_place:
                for j in range(sk_len):
                    d = start + j
                    leave_map[(emp_id, d)] = "SK"
                    occupied.add(d)
                    daily_leave_count[d] += 1

    return leave_map
