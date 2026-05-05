"""
AIRNAV ATC Scheduling System V2
Monthly scheduling with random dummy data, multi-algorithm approach.
Based on COMPUTING AIRnav.pdf specifications.
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import random
from datetime import datetime

from config import SHIFTS, CONSTRAINTS, NON_DUTY, HARI, get_month_info, SECTORS, HSA
from data_generator import generate_employees, generate_leave_schedule
from engine import (
    random_schedule, rule_based_schedule, harmony_search,
    evaluate_hard_constraints, calculate_fatigue, fitness_function
)

# ============================================================
# PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="AIRNAV ATC Scheduling System V2",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# CUSTOM CSS — ATC Control Room Dark Theme
# ============================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@400;500;600;700&family=Share+Tech+Mono&display=swap');

.stApp {
    background: linear-gradient(135deg, #0a0e17 0%, #0d1525 50%, #0a1628 100%);
    color: #e0e6ed;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1117 0%, #161b22 100%) !important;
    border-right: 1px solid #1e3a5f !important;
}

h1, h2, h3 { font-family: 'Rajdhani', sans-serif !important; color: #00d4ff !important; }

.kpi-card {
    background: linear-gradient(135deg, #0d1525 0%, #1a2332 100%);
    border: 1px solid #1e3a5f; border-radius: 12px;
    padding: 18px; text-align: center;
    box-shadow: 0 4px 15px rgba(0,212,255,0.08);
}
.kpi-value { font-family: 'Share Tech Mono'; font-size: 2rem; font-weight: 700; }
.kpi-label { font-family: 'Rajdhani'; color: #8892a4; font-size: 0.85rem; text-transform: uppercase; }

.schedule-table {
    width: 100%; border-collapse: collapse; font-family: 'Share Tech Mono';
    font-size: 0.7rem; margin: 10px 0;
}
.schedule-table th {
    background: #1a2332; color: #00d4ff; padding: 4px 3px;
    border: 1px solid #1e3a5f; position: sticky; top: 0; z-index: 1;
    font-size: 0.65rem;
}
.schedule-table td {
    padding: 3px 2px; border: 1px solid #1e3a5f; text-align: center;
    font-size: 0.65rem; white-space: nowrap;
}
.cell-pagi { background: #1b5e20; color: #a5d6a7; }
.cell-siang { background: #e65100; color: #ffe0b2; }
.cell-malam { background: #b71c1c; color: #ef9a9a; }
.cell-libur { background: #37474f; color: #90a4ae; }
.cell-cuti { background: #1565c0; color: #90caf9; }
.cell-diklat { background: #6a1b9a; color: #ce93d8; }
.cell-sakit { background: #c62828; color: #ffffff; font-weight: bold; }
.cell-weekend { background: #263238; }

.sector-badge {
    display: inline-block; padding: 2px 8px; border-radius: 4px;
    font-family: 'Share Tech Mono'; font-size: 0.7rem; font-weight: bold;
}
.badge-twr { background: #1e88e5; color: white; }
.badge-app { background: #43a047; color: white; }

.status-bar {
    background: linear-gradient(90deg, #0d1525, #1a2332);
    border: 1px solid #1e3a5f; border-radius: 8px;
    padding: 10px 20px; margin: 10px 0;
    font-family: 'Share Tech Mono'; font-size: 0.8rem; color: #00d4ff;
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# SESSION STATE
# ============================================================
defaults = {
    "employees": None, "leave_map": None, "schedule": None,
    "optimized_schedule": None, "fitness_history": None,
    "avg_fitness_history": None, "optimized_fitness": None,
    "num_days": 30, "days_info": None, "traffic": "HIGH",
    "num_employees": 100,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


def get_cell_class(val, traffic):
    """Return CSS class for a cell value."""
    if val in SHIFTS.get(traffic, {}):
        t = SHIFTS[traffic][val]["type"]
        if t == "pagi": return "cell-pagi"
        if t == "siang": return "cell-siang"
        if t == "malam": return "cell-malam"
    if val == "L": return "cell-libur"
    if val == "CT" or val == "CAP": return "cell-cuti"
    if val == "DK": return "cell-diklat"
    if val == "SK": return "cell-sakit"
    return ""

def get_fatigue_level(score):
    if score <= 25: return "Low", "#00e676"
    elif score <= 45: return "Medium", "#ffc107"
    else: return "High", "#ff1744"


# ============================================================
# MAIN
# ============================================================
def main():
    # ---- SIDEBAR ----
    with st.sidebar:
        st.markdown("""
        <div style="text-align:center; padding:10px;">
            <h2 style="font-family:Rajdhani; margin:0;">✈️ AIRNAV ATC</h2>
            <p style="font-family:Share Tech Mono; color:#00d4ff; font-size:0.8rem;">
            SCHEDULING SYSTEM V2</p>
        </div>""", unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("### 📡 KONFIGURASI")

        traffic = st.selectbox("Traffic Category", ["HIGH", "MEDIUM", "LOW"],
                               index=["HIGH", "MEDIUM", "LOW"].index(st.session_state.traffic))
        if traffic != st.session_state.traffic:
            st.session_state.traffic = traffic
            st.session_state.schedule = None
            st.session_state.optimized_schedule = None

        num_emp = st.number_input("Jumlah Pegawai", min_value=10, max_value=1000,
                                  value=st.session_state.num_employees, step=10)
        st.session_state.num_employees = num_emp

        col_y, col_m = st.columns(2)
        with col_y:
            year = st.number_input("Tahun", 2025, 2030, 2026)
        with col_m:
            month = st.number_input("Bulan", 1, 12, 6)

        num_days, days_info = get_month_info(year, month)
        st.session_state.num_days = num_days
        st.session_state.days_info = days_info

        # Shift Info
        st.markdown("### 📋 SHIFT INFO")
        shifts_def = SHIFTS[traffic]
        for code, info in shifts_def.items():
            emoji = "🟢" if info["type"] == "pagi" else "🟡" if info["type"] == "siang" else "🔴"
            st.markdown(f"{emoji} **{code}** — {info['label']} ({info['start']:.0f}:00-{info['end'] % 24:.0f}:00, {info['hours']}j)")

        st.markdown("---")

        # GENERATE
        if st.button("🔄 GENERATE DATA & SCHEDULE", use_container_width=True, type="primary"):
            seed = random.randint(0, 999999)
            emps = generate_employees(num_emp, seed)
            leave = generate_leave_schedule(emps, num_days, seed + 1)
            sched = random_schedule(traffic, emps, num_days, leave)

            st.session_state.employees = emps
            st.session_state.leave_map = leave
            st.session_state.schedule = sched
            st.session_state.optimized_schedule = None
            st.session_state.fitness_history = None
            st.rerun()

        # OPTIMIZE
        if st.session_state.schedule and st.session_state.employees and not st.session_state.optimized_schedule:
            if st.button("🚀 RUN OPTIMIZATION (Harmony Search)", use_container_width=True):
                emps_opt = st.session_state.employees
                leave_opt = st.session_state.leave_map or {}
                progress = st.progress(0, text="Initializing Harmony Search...")

                def cb(it, mx, best):
                    progress.progress((it+1)/mx, text=f"Iterasi {it+1}/{mx} | Best Fitness: {best:.0f}")

                opt, opt_fit, bh, ah = harmony_search(
                    traffic, emps_opt, num_days, leave_opt,
                    initial_schedule=st.session_state.schedule,
                    progress_callback=cb,
                )
                st.session_state.optimized_schedule = opt
                st.session_state.fitness_history = bh
                st.session_state.avg_fitness_history = ah
                st.session_state.optimized_fitness = opt_fit
                progress.empty()
                st.rerun()

        if st.session_state.optimized_schedule:
            st.success("✅ Jadwal telah dioptimasi!")

        # Stats
        if st.session_state.employees:
            emps = st.session_state.employees
            leave = st.session_state.leave_map or {}
            twr = sum(1 for e in emps if e["sector"] == "TWR")
            app = sum(1 for e in emps if e["sector"] == "APP")
            ct = len(set(k[0] for k, v in leave.items() if v == "CT"))
            dk = len(set(k[0] for k, v in leave.items() if v == "DK"))
            sk = len(set(k[0] for k, v in leave.items() if v == "SK"))

            st.markdown("### 👥 PERSONNEL")
            st.markdown(f"Total: **{len(emps)}** pegawai")
            st.markdown(f"🔵 TWR: **{twr}** | 🟢 APP: **{app}**")
            st.markdown(f"📅 Cuti: **{ct}** | 📚 Diklat: **{dk}** | 🏥 Sakit: **{sk}**")

    # ---- HEADER ----
    now = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    st.markdown(f"""
    <div class="status-bar">
        📡 AIRNAV ATC SCHEDULING SYSTEM V2 &nbsp;|&nbsp;
        🕐 {now} &nbsp;|&nbsp;
        📊 Traffic: {traffic} &nbsp;|&nbsp;
        👥 {st.session_state.num_employees} Pegawai &nbsp;|&nbsp;
        📅 {num_days} Hari
    </div>""", unsafe_allow_html=True)

    # ---- KPI ----
    active = st.session_state.optimized_schedule or st.session_state.schedule
    if active and st.session_state.employees:
        emps = st.session_state.employees
        fatigue = calculate_fatigue(active, traffic, emps, num_days)
        violations = evaluate_hard_constraints(active, traffic, emps, num_days)
        fit = fitness_function(active, traffic, emps, num_days)
        high_fat = sum(1 for s in fatigue.values() if get_fatigue_level(s)[0] == "High")

        c1, c2, c3, c4, c5 = st.columns(5)
        for col, label, value, color in [
            (c1, "FITNESS SCORE", f"{fit:.0f}", "#00d4ff"),
            (c2, "VIOLATIONS", str(violations), "#ff1744" if violations > 0 else "#00e676"),
            (c3, "ACTIVE STAFF", str(len(emps)), "#42a5f5"),
            (c4, "HIGH FATIGUE", str(high_fat), "#ff1744" if high_fat > 0 else "#00e676"),
            (c5, "STATUS", "OPTIMIZED" if st.session_state.optimized_schedule else "INITIAL",
             "#00e676" if st.session_state.optimized_schedule else "#ffc107"),
        ]:
            col.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-value" style="color:{color};">{value}</div>
                <div class="kpi-label">{label}</div>
            </div>""", unsafe_allow_html=True)

        # ---- TABS ----
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📋 SCHEDULE GRID", "📊 FATIGUE ANALYSIS",
            "🔄 OPTIMIZATION RESULT", "💡 RECOMMENDATIONS", "🤖 AI EXPLANATION"
        ])

        # ---- TAB 1: SCHEDULE GRID ----
        with tab1:
            st.markdown("### 📋 Jadwal Dinas ATC")
            days_info = st.session_state.days_info

            # Sector filter
            sector_filter = st.selectbox("Filter Sektor:", ["ALL"] + SECTORS, key="sector_f")

            filtered = emps if sector_filter == "ALL" else [e for e in emps if e["sector"] == sector_filter]

            # Pagination
            page_size = 50
            total_pages = max(1, (len(filtered) - 1) // page_size + 1)
            page = st.number_input("Halaman", 1, total_pages, 1, key="page_grid") - 1
            start_i = page * page_size
            page_emps = filtered[start_i:start_i + page_size]

            # Build HTML table
            header = "<tr><th>NO</th><th>ID</th><th>INI</th><th>SEKTOR</th>"
            for di in days_info:
                weekend_cls = ' class="cell-weekend"' if di["is_weekend"] else ""
                header += f'<th{weekend_cls}>{di["date"]}<br>{di["day"]}</th>'
            header += "<th>JML</th></tr>"

            rows = ""
            for emp in page_emps:
                eid = emp["id"]
                badge = f'<span class="sector-badge badge-{emp["sector"].lower()}">{emp["sector"]}</span>'
                row = f"<tr><td>{emp['no']}</td><td>{eid}</td><td><b>{emp['initial']}</b></td><td>{badge}</td>"
                work_count = 0
                for d in range(num_days):
                    val = active.get((eid, d), "L")
                    cls = get_cell_class(val, traffic)
                    if days_info[d]["is_weekend"] and not cls:
                        cls = "cell-weekend"
                    row += f'<td class="{cls}">{val}</td>'
                    if val in shifts_def:
                        work_count += 1
                row += f"<td><b>{work_count}</b></td></tr>"
                rows += row

            st.markdown(f"""
            <div style="overflow-x:auto; max-height:600px; overflow-y:auto;">
                <table class="schedule-table">{header}{rows}</table>
            </div>""", unsafe_allow_html=True)

            st.caption(f"Menampilkan {len(page_emps)} dari {len(filtered)} pegawai (halaman {page+1}/{total_pages})")

        # ---- TAB 2: FATIGUE ANALYSIS ----
        with tab2:
            st.markdown("### 📊 Analisis Fatigue")
            # Show top 30 highest fatigue
            sorted_fat = sorted(fatigue.items(), key=lambda x: x[1], reverse=True)[:30]
            names = []
            scores = []
            colors = []
            for eid, sc in sorted_fat:
                emp = next((e for e in emps if e["id"] == eid), None)
                if emp:
                    names.append(f"{emp['initial']} ({emp['sector']})")
                    scores.append(sc)
                    colors.append(get_fatigue_level(sc)[1])

            fig = go.Figure(go.Bar(
                x=names, y=scores,
                marker_color=colors,
                text=scores, textposition='outside',
                textfont=dict(family="Share Tech Mono", size=10),
            ))
            fig.add_hline(y=15, line_dash="dash", line_color="#00e676",
                         annotation_text="Low", annotation_position="top right")
            fig.add_hline(y=30, line_dash="dash", line_color="#ffc107",
                         annotation_text="Medium", annotation_position="top right")
            fig.update_layout(
                title="Top 30 Fatigue Score (Tertinggi)",
                template="plotly_dark", paper_bgcolor="#0d1525",
                plot_bgcolor="#0d1525", height=400,
                font=dict(family="Rajdhani"),
                xaxis_title="Pegawai", yaxis_title="Fatigue Score",
            )
            st.plotly_chart(fig, use_container_width=True)

            # Distribution pie
            levels = {"Low": 0, "Medium": 0, "High": 0}
            for s in fatigue.values():
                levels[get_fatigue_level(s)[0]] += 1
            fig2 = go.Figure(go.Pie(
                labels=list(levels.keys()), values=list(levels.values()),
                marker_colors=["#00e676", "#ffc107", "#ff1744"],
                hole=0.4
            ))
            fig2.update_layout(title="Distribusi Level Fatigue",
                              template="plotly_dark", paper_bgcolor="#0d1525", height=350)
            st.plotly_chart(fig2, use_container_width=True)

        # ---- TAB 3: OPTIMIZATION RESULT ----
        with tab3:
            if st.session_state.optimized_schedule and st.session_state.fitness_history:
                st.markdown("### 🔄 Hasil Optimasi Harmony Search")

                init_fit = fitness_function(st.session_state.schedule, traffic, emps, num_days)
                opt_fit = st.session_state.optimized_fitness
                pct = (init_fit - opt_fit) / init_fit * 100 if init_fit > 0 else 0

                c1, c2, c3 = st.columns(3)
                c1.metric("Before", f"{init_fit:.0f}")
                c2.metric("After", f"{opt_fit:.0f}")
                c3.metric("Improvement", f"{pct:.1f}%")

                # Convergence
                bh = st.session_state.fitness_history
                ah = st.session_state.avg_fitness_history
                fig = go.Figure()
                fig.add_trace(go.Scatter(y=bh, name="Best", line=dict(color="#00d4ff", width=2)))
                fig.add_trace(go.Scatter(y=ah, name="Average", line=dict(color="#ffc107", width=1, dash="dot")))
                fig.update_layout(
                    title="Convergence Graph",
                    template="plotly_dark", paper_bgcolor="#0d1525", plot_bgcolor="#0d1525",
                    xaxis_title="Iteration", yaxis_title="Fitness (lower = better)",
                    height=400, font=dict(family="Rajdhani"),
                )
                st.plotly_chart(fig, use_container_width=True)

                # Fatigue comparison
                fat_before = calculate_fatigue(st.session_state.schedule, traffic, emps, num_days)
                fat_after = calculate_fatigue(st.session_state.optimized_schedule, traffic, emps, num_days)
                top_ids = sorted(fat_before.keys(), key=lambda x: fat_before[x], reverse=True)[:20]
                names_b, vals_b, vals_a = [], [], []
                for eid in top_ids:
                    emp = next((e for e in emps if e["id"] == eid), None)
                    if emp:
                        names_b.append(emp["initial"])
                        vals_b.append(fat_before[eid])
                        vals_a.append(fat_after[eid])

                fig3 = go.Figure()
                fig3.add_trace(go.Bar(x=names_b, y=vals_b, name="Before", marker_color="#ef5350"))
                fig3.add_trace(go.Bar(x=names_b, y=vals_a, name="After", marker_color="#66bb6a"))
                fig3.update_layout(
                    title="Fatigue Comparison (Top 20)", barmode="group",
                    template="plotly_dark", paper_bgcolor="#0d1525", plot_bgcolor="#0d1525",
                    height=400, font=dict(family="Rajdhani"),
                )
                st.plotly_chart(fig3, use_container_width=True)
            else:
                st.info("Klik 'RUN OPTIMIZATION (Harmony Search)' di sidebar untuk memulai optimasi.")

        # ---- TAB 4: RECOMMENDATIONS ----
        with tab4:
            st.markdown("### 💡 Rekomendasi")
            recs = []
            for emp in emps:
                eid = emp["id"]
                sc = fatigue.get(eid, 0)
                lvl, _ = get_fatigue_level(sc)
                work_d = sum(1 for d in range(num_days) if active.get((eid, d)) in shifts_def)
                if lvl == "High":
                    recs.append(f"🔴 **{emp['initial']}** ({eid}): Fatigue TINGGI (skor {sc}). Kurangi shift malam.")
                if work_d >= num_days * 0.8:
                    recs.append(f"⚠️ **{emp['initial']}** ({eid}): Bekerja {work_d}/{num_days} hari — terlalu padat.")

            if violations > 0:
                recs.insert(0, f"🚨 Terdapat **{violations}** pelanggaran hard constraint. Jalankan optimasi.")

            if not recs:
                st.success("✅ Tidak ada rekomendasi kritis — jadwal sudah baik!")
            else:
                for r in recs[:20]:
                    st.markdown(r)
                if len(recs) > 20:
                    st.caption(f"... dan {len(recs)-20} rekomendasi lainnya.")

        # ---- TAB 5: AI EXPLANATION ----
        with tab5:
            st.markdown("### 🤖 Penjelasan AI")
            st.markdown("""
            **Algoritma yang digunakan:**
            1. **Rule-Based Generator** — Membuat jadwal awal berdasarkan aturan (coverage, distribusi shift)
            2. **Probabilistic Simulation** — Cuti, diklat, sakit di-generate secara random dengan distribusi realistis
            3. **Harmony Search Algorithm** (mandatory) — Mengoptimalkan jadwal menggunakan metaheuristic

            **Parameter HSA:** HMS=20, HMCR=0.88, PAR=0.35

            **Fatigue Scoring:**
            - Shift Pagi: +1 | Siang: +1.5 | Malam: +2.5
            - Konsekutif malam 2x: +1.5 bonus
            - Kerja >3 hari berturut: +1 per hari
            - Recovery saat libur: -0.3 per hari
            """)

            st.markdown("**Hard Constraints (dari Fatigue Management 2025-2029):**")
            cons = CONSTRAINTS[traffic]
            st.markdown(f"""
            - Max jam kerja shift: **{cons['max_shift_hours']}** jam
            - Max jam malam: **{cons['max_night_hours']}** jam
            - Max hari berturut: **{cons['max_consecutive_days']}** hari
            - Max jam/minggu: **{cons['max_weekly_hours']}** jam
            - Rest antar shift: min **11** jam
            - Setelah 1 malam: rest **30** jam
            - Setelah 2 malam: rest **54** jam
            """)

    else:
        # Welcome screen
        st.markdown("""
        <div style="text-align:center; padding:80px 20px;">
            <h1 style="font-size:3rem;">✈️ AIRNAV ATC SCHEDULING SYSTEM V2</h1>
            <p style="font-family:Share Tech Mono; color:#8892a4; font-size:1.1rem;">
            Sistem Penjadwalan ATC dengan Multi-Algorithm Approach<br>
            Klik <b>GENERATE DATA & SCHEDULE</b> di sidebar untuk memulai
            </p>
        </div>
        """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
