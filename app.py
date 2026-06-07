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
from io import BytesIO
from datetime import datetime

from config import SHIFTS, CONSTRAINTS, NON_DUTY, HARI, get_month_info, SECTORS, HSA
from data_generator import generate_employees, generate_leave_schedule
from engine import (
    random_schedule, rule_based_schedule, harmony_search,
    evaluate_hard_constraints, calculate_fatigue, fitness_function,
    get_violation_details
)

# ============================================================
# PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="AIRNAV ATC Scheduling System V2",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# CUSTOM CSS - Scheduling-first dark operations interface
# ============================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@600;700;800&display=swap');

:root {
    --bg: #060b14;
    --sidebar: #0b1220;
    --surface: #111827;
    --surface-raised: #162033;
    --surface-hover: #1b2940;
    --surface-soft: #0d1524;
    --border: #2b3a55;
    --border-strong: #3f5a78;
    --text: #f8fafc;
    --text-secondary: #cbd5e1;
    --muted: #cbd5e1;
    --subtle: #94a3b8;
    --accent: #38bdf8;
    --success: #22c55e;
    --warning: #f59e0b;
    --danger: #ef4444;
    --radius-card: 12px;
    --radius-chart: 10px;
    --radius-control: 8px;
    --radius-badge: 6px;
    --radius-table: 4px;
}

html, body, [class*="css"], .stApp {
    font-family: 'Inter', sans-serif !important;
}

p, label, button, input, textarea, select,
[role="option"], [role="tab"],
[data-testid="stCaptionContainer"],
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stSelectbox"],
[data-testid="stNumberInput"],
[data-testid="stDownloadButton"],
[data-testid="stButton"] {
    font-family: 'Inter', sans-serif !important;
}

.stApp {
    background: var(--bg);
    color: var(--text);
}

[data-testid="stAppViewContainer"] {
    background: var(--bg);
}

[data-testid="stHeader"] {
    background: rgba(6, 11, 20, 0.94);
    border-bottom: 1px solid rgba(43, 58, 85, 0.72);
}

p, label, span, div {
    color: var(--text);
}

[data-testid="stMarkdownContainer"] {
    color: var(--text);
}

[data-testid="stSidebar"] {
    background: var(--sidebar) !important;
    border-right: 1px solid var(--border-strong) !important;
    box-shadow: 12px 0 32px rgba(0, 0, 0, 0.18);
}

[data-testid="stSidebar"] > div:first-child {
    padding-top: 0.35rem;
}

.sidebar-brand {
    padding: 0.8rem 0.25rem 0.7rem;
    text-align: center;
}

.sidebar-brand-name {
    font-family: 'Space Grotesk', sans-serif !important;
    margin: 0;
    color: #f8fafc !important;
    font-size: 2rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    line-height: 0.95;
}

.sidebar-product-name {
    font-family: 'Space Grotesk', sans-serif;
    color: var(--accent);
    font-size: 1.0625rem;
    font-weight: 600;
    line-height: 1.3;
    margin-top: 0.48rem;
}

[data-testid="stSidebar"] hr {
    border-color: var(--border-strong);
    margin: 0.55rem 0 1.375rem;
}

[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
    color: var(--muted) !important;
}

h1, h2, h3 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: var(--text) !important;
    letter-spacing: -0.03em;
}

h1 {
    font-weight: 700 !important;
}

h2, h3 {
    font-weight: 600 !important;
}

h3 {
    color: #f8fafc !important;
}

[data-testid="stSidebar"] h3 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: #f8fafc !important;
    font-size: 1rem !important;
    font-weight: 700 !important;
    line-height: 1.2 !important;
    letter-spacing: -0.03em !important;
    margin: 0 !important;
    padding: 0 0 1rem !important;
}

.block-container {
    max-width: none !important;
    padding: 1.75rem 2.25rem 3rem !important;
}

.page-header {
    padding: 1.75rem 0 0;
    margin-bottom: 2.125rem;
}

.page-header.welcome {
    width: 100%;
    max-width: 960px;
    margin-right: auto;
    margin-left: auto;
    text-align: center;
}

.page-header.welcome h1::after {
    left: 50%;
    transform: translateX(-50%);
}

.page-header.welcome .header-chips {
    margin-right: auto;
    margin-left: auto;
    text-align: center;
}

.page-header.compact {
    width: 100%;
    padding-top: 1.25rem;
    margin-bottom: 1.25rem;
    text-align: left;
}

.page-header.compact .header-chips {
    margin-top: 0;
    min-height: 68px;
    align-items: stretch;
}

.page-header.compact .meta-chip {
    min-height: 68px;
}

.page-header h1 {
    position: relative;
    display: inline-block;
    padding-bottom: 0.55rem;
    font-size: 4.25rem;
    font-weight: 800 !important;
    line-height: 1;
    letter-spacing: -0.04em;
    margin: 0;
    color: #f8fafc !important;
    text-shadow: none;
}

.page-header h1::after {
    content: "";
    position: absolute;
    left: 0;
    bottom: 0;
    width: 72px;
    height: 3px;
    background: var(--accent);
    border-radius: 3px;
}

.page-header p {
    color: var(--text-secondary);
    font-size: 1rem;
    line-height: 1.6;
    margin: 0.65rem 0 0;
}

.header-chips {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    align-items: stretch;
    width: 100%;
    min-height: 68px;
    margin-top: 1.3rem;
    padding: 0;
    background: var(--surface-soft);
    border: 1px solid #27415f;
    border-radius: var(--radius-control);
    overflow: hidden;
}

.meta-chip {
    font-family: 'Inter', sans-serif;
    position: relative;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 0.28rem;
    min-width: 0;
    min-height: 68px;
    padding: 0.75rem 1rem;
    background: transparent;
    border: none;
    border-radius: 0;
    color: var(--text-secondary);
    font-size: 0.8rem;
    font-weight: 500;
    text-align: center;
}

.meta-chip:not(:last-child)::after {
    content: "";
    position: absolute;
    top: 0.75rem;
    right: 0;
    bottom: 0.75rem;
    width: 1px;
    background: var(--border-strong);
}

.meta-chip-label {
    color: var(--subtle);
    font-size: 0.94rem;
    font-weight: 600;
    letter-spacing: 0.04em;
    text-transform: uppercase;
}

.meta-chip-label::after {
    content: "";
}

.meta-chip-value {
    color: var(--text);
    font-size: 0.96rem;
    font-weight: 700;
    line-height: 1.2;
}

.meta-chip.status-optimized {
    background: transparent;
}

.meta-chip.status-optimized .meta-chip-value {
    color: #86efac;
}

.meta-chip.status-initial {
    background: transparent;
}

.meta-chip.status-initial .meta-chip-value {
    color: #fbbf24;
}

.meta-chip.traffic-high {
    background: transparent;
}

.meta-chip.traffic-high .meta-chip-value {
    color: #f87171;
}

.meta-chip.traffic-medium {
    background: transparent;
}

.meta-chip.traffic-medium .meta-chip-value {
    color: #fbbf24;
}

.meta-chip.traffic-low {
    background: transparent;
}

.meta-chip.traffic-low .meta-chip-value {
    color: #4ade80;
}

.section-kicker {
    font-family: 'Inter', sans-serif;
    color: var(--subtle);
    font-size: 0.69rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.09em;
    margin-bottom: 0.35rem;
}

.roster-title {
    font-family: 'Space Grotesk', sans-serif;
    display: inline-block;
    font-size: 1.2rem;
    font-weight: 600;
    line-height: 1.22;
    letter-spacing: -0.025em;
    color: #f8fafc;
}

.roster-subtitle {
    font-family: 'Inter', sans-serif;
    color: var(--text-secondary);
    font-size: 0.81rem;
    line-height: 1.45;
    margin-top: 0.38rem;
}

.roster-section-heading {
    padding: 0.15rem 0 0;
}

.roster-section-heading .roster-title {
    display: block;
    font-size: 1.625rem;
    font-weight: 700;
    line-height: 1.2;
    color: #f8fafc;
}

.roster-section-heading .roster-subtitle {
    margin-top: 0.32rem;
}

.roster-filter-label {
    margin: 1.25rem 0 0.625rem;
    color: var(--text-secondary);
    font-family: 'Inter', sans-serif;
    font-size: 1rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}

.kpi-strip {
    display: grid;
    grid-template-columns: repeat(5, minmax(0, 1fr));
    border: 1px solid var(--border-strong);
    background: var(--surface-soft);
    margin: 0.85rem 0 1.15rem;
    border-radius: var(--radius-card);
    overflow: hidden;
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.16);
}

.kpi-item {
    position: relative;
    padding: 0.72rem 0.95rem;
    border-right: 1px solid var(--border-strong);
}

.kpi-item::before {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 2px;
    background: var(--border);
    opacity: 1;
}

.kpi-item.status-optimized::before,
.kpi-item.semantic-success::before {
    background: var(--success);
}

.kpi-item.status-optimized .kpi-value,
.kpi-item.semantic-success .kpi-value {
    color: #4ade80;
}

.kpi-item.status-initial::before,
.kpi-item.semantic-warning::before {
    background: var(--warning);
}

.kpi-item.status-initial .kpi-value,
.kpi-item.semantic-warning .kpi-value {
    color: #fbbf24;
}

.kpi-item.semantic-danger::before {
    background: var(--danger);
}

.kpi-item.semantic-danger .kpi-value {
    color: #f87171;
}

.kpi-item:last-child {
    border-right: none;
}

.kpi-label {
    font-family: 'Space Grotesk', sans-serif;
    color: #b5bdc7;
    font-size: 0.66rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
}

.kpi-value {
    font-family: 'Space Grotesk', sans-serif;
    color: var(--text);
    font-size: 1rem;
    font-weight: 700;
    margin-top: 0.25rem;
}

.roster-toolbar {
    margin-bottom: 1.25rem;
}

.schedule-shell {
    width: 100%;
    max-height: 68vh;
    min-height: 520px;
    overflow: auto;
    border: 1px solid var(--border-strong);
    background: var(--surface);
    border-radius: var(--radius-table);
    box-shadow: 0 14px 32px rgba(0, 0, 0, 0.2);
}

.schedule-table {
    width: max-content;
    min-width: 100%;
    border-collapse: separate;
    border-spacing: 0;
    font-family: 'Inter';
    font-size: 0.72rem;
}
            
.schedule-table th {
    background: var(--surface-raised);
    color: var(--text-secondary);
    padding: 0.55rem 0.5rem;
    border-right: 1px solid #334155;
    border-bottom: 1px solid #334155;
    position: sticky;
    top: 0;
    z-index: 3;
    min-width: 42px;
    font-size: 0.65rem;
    font-weight: 600;
    line-height: 1.35;
}

.schedule-table td {
    color: var(--text-secondary);
    height: 34px;
    padding: 0.38rem 0.45rem;
    border-right: 1px solid #334155;
    border-bottom: 1px solid #334155;
    text-align: center;
    font-size: 0.68rem;
    white-space: nowrap;
}

.schedule-table tr:hover td {
    filter: brightness(1.13);
    box-shadow: inset 0 1px rgba(56, 189, 248, 0.12), inset 0 -1px rgba(56, 189, 248, 0.12);
}

.schedule-table th:nth-child(-n+4),
.schedule-table td:nth-child(-n+4) {
    position: sticky;
    z-index: 2;
}

.schedule-table th:nth-child(-n+4) {
    z-index: 5;
}

.schedule-table th:nth-child(1), .schedule-table td:nth-child(1) { left: 0; min-width: 46px; }
.schedule-table th:nth-child(2), .schedule-table td:nth-child(2) { left: 46px; min-width: 82px; }
.schedule-table th:nth-child(3), .schedule-table td:nth-child(3) { left: 128px; min-width: 64px; }
.schedule-table th:nth-child(4), .schedule-table td:nth-child(4) { left: 192px; min-width: 72px; }
.schedule-table td:nth-child(-n+4) { background: #131d2e; }
            
.schedule-table td.cell-pagi { background: #166534; color: #dcfce7; }
.schedule-table td.cell-pagi-2 { background: #15803d; color: #dcfce7; }
.schedule-table td.cell-siang { background: #92400e; color: #fef3c7; }
.schedule-table td.cell-siang-2 { background: #b45309; color: #fff7ed; }
.schedule-table td.cell-malam { background: #7f1d1d; color: #fee2e2; }
.schedule-table td.cell-malam-2 { background: #991b1b; color: #fee2e2; }
.schedule-table td.cell-libur { background: #1e293b; color: #cbd5e1; }
.schedule-table td.cell-cuti { background: #1d4ed8; color: #dbeafe; }
.schedule-table td.cell-diklat { background: #6d28d9; color: #f3e8ff; }
.schedule-table td.cell-sakit { background: #be123c; color: #ffe4e6; font-weight: 600; }
.cell-weekend { background: #0f1724; color: var(--subtle); }

.sector-badge {
    display: inline-block;
    padding: 2px 6px;
    border: 1px solid var(--border-strong);
    border-radius: var(--radius-badge);
    font-family: 'Inter';
    font-size: 0.62rem;
    font-weight: 600;
}
.badge-twr { background: #1b2940; color: #cbd5e1; }
.badge-app { background: #202536; color: #e2e8f0; }

.stDownloadButton {
    display: flex;
    justify-content: flex-end;
    margin-top: 1.75rem;
}

.stDownloadButton button {
    width: auto !important;
    min-width: 0 !important;
    height: 40px !important;
    min-height: 40px;
    padding: 0.42rem 0.72rem !important;
    background: rgba(14, 165, 233, 0.12) !important;
    color: #eaf6ff !important;
    border: 1px solid rgba(56, 189, 248, 0.45) !important;
    border-radius: var(--radius-control) !important;
    font-size: 0.76rem !important;
    font-weight: 600 !important;
    cursor: pointer !important;
    box-shadow: none !important;
    transition: background-color 150ms ease, border-color 150ms ease, color 150ms ease !important;
}

.stDownloadButton button:hover {
    background: rgba(14, 165, 233, 0.2) !important;
    color: #ffffff !important;
    border-color: rgba(125, 211, 252, 0.72) !important;
    box-shadow: none !important;
}

.stButton button {
    background: var(--surface-raised) !important;
    color: var(--text) !important;
    border: 1px solid var(--border-strong) !important;
    border-radius: var(--radius-control) !important;
    font-weight: 600 !important;
    min-height: 40px;
}

.stButton button:hover {
    background: var(--surface-hover) !important;
    border-color: var(--border-strong) !important;
}

.stButton button[kind="primary"] {
    background: #0ea5e9 !important;
    color: #f8fafc !important;
    border: 1px solid var(--accent) !important;
    box-shadow: none;
}

.stButton button[kind="primary"]:hover {
    background: #0284c7 !important;
}

[data-testid="stSidebar"] .stButton button[kind="primary"] {
    min-height: 46px;
    font-size: 0.86rem;
    font-weight: 700 !important;
    letter-spacing: 0.01em;
    border-color: var(--accent) !important;
    box-shadow: none;
}

[data-testid="stSidebar"] .stButton button[kind="primary"]:hover {
    border-color: #7dd3fc !important;
    box-shadow: none;
}

[data-testid="stSidebar"] .stButton button[kind="secondary"] {
    background: var(--surface-raised) !important;
    color: var(--text-secondary) !important;
    border-color: var(--border-strong) !important;
}

[data-testid="stSidebar"] .stButton button[kind="secondary"]:hover {
    background: var(--surface-hover) !important;
    color: var(--text) !important;
    border-color: var(--accent) !important;
}

[data-testid="stSelectbox"] label,
[data-testid="stNumberInput"] label {
    color: var(--text-secondary) !important;
    font-size: 0.73rem !important;
    font-weight: 500 !important;
}

[data-testid="stSidebar"] [data-testid="stSelectbox"] label,
[data-testid="stSidebar"] [data-testid="stNumberInput"] label {
    font-size: 0.875rem !important;
}

.st-key-violation_sector_filter [data-testid="stSelectbox"] label {
    margin-bottom: 0.625rem !important;
    color: var(--text-secondary) !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 1rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.08em;
    line-height: 1.3;
    text-transform: uppercase;
}

[data-baseweb="select"] > div,
[data-testid="stNumberInput"] input {
    background: var(--surface-raised) !important;
    border-color: var(--border-strong) !important;
    color: var(--text) !important;
    border-radius: var(--radius-control) !important;
}

[data-baseweb="popover"],
[data-baseweb="menu"],
[role="listbox"] {
    background: var(--surface-raised) !important;
    color: var(--text) !important;
    border: 1px solid var(--border-strong) !important;
    border-radius: var(--radius-control) !important;
    box-shadow: 0 16px 34px rgba(0, 0, 0, 0.38) !important;
    overflow: hidden;
}

[role="option"] {
    background: var(--surface-raised) !important;
    color: var(--text) !important;
}

[role="option"]:hover,
[role="option"][aria-selected="true"] {
    background: #1d3048 !important;
    color: #ffffff !important;
}

[data-baseweb="select"] span,
[data-baseweb="select"] input {
    color: var(--text) !important;
}

[data-testid="stNumberInput"] button {
    background: var(--surface-raised) !important;
    color: var(--text-secondary) !important;
    border-color: var(--border-strong) !important;
}

[data-testid="stNumberInput"] button:hover {
    background: var(--surface-hover) !important;
    color: var(--text) !important;
}

[data-testid="stExpander"] {
    background: var(--surface);
    border: 1px solid var(--border-strong) !important;
    border-radius: var(--radius-control) !important;
}

[data-testid="stExpander"] details,
[data-testid="stExpander"] summary,
[data-testid="stExpander"] [data-testid="stExpanderDetails"] {
    background: var(--surface) !important;
    color: var(--text-secondary) !important;
}

[data-testid="stExpander"] summary:hover,
[data-testid="stExpander"] summary:focus,
[data-testid="stExpander"] details[open] > summary {
    background: var(--surface-raised) !important;
    color: var(--text) !important;
}

[data-testid="stExpander"] summary p,
[data-testid="stExpander"] summary span,
[data-testid="stExpander"] summary svg {
    color: inherit !important;
}

[data-testid="stExpander"] [data-testid="stExpanderDetails"] p,
[data-testid="stExpander"] [data-testid="stExpanderDetails"] span,
[data-testid="stExpander"] [data-testid="stExpanderDetails"] strong {
    color: var(--text-secondary) !important;
}

[data-testid="stTabs"] {
    margin-top: 0;
}

[data-testid="stTabs"] [data-baseweb="tab-list"] {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 0;
    width: 100%;
    padding: 0.25rem 0.4rem;
    background: var(--surface-soft);
    border: 1px solid var(--border);
    border-radius: 6px;
}

[data-testid="stTabs"] [data-baseweb="tab"] {
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    width: 100%;
    min-height: 46px;
    padding: 0.55rem 1rem 0.7rem;
    border: none;
    border-radius: 0;
    background: transparent;
    color: var(--subtle);
    font-family: 'Inter', sans-serif;
    font-size: 0.9375rem;
    font-weight: 600;
    text-align: center;
    cursor: pointer;
    transition: color 150ms ease, background-color 150ms ease;
}

[data-testid="stTabs"] [data-baseweb="tab"]:hover {
    background: rgba(56, 189, 248, 0.08);
    color: #e2e8f0;
}

[data-testid="stTabs"] [data-baseweb="tab"]::after {
    content: "";
    position: absolute;
    right: 20%;
    bottom: 0;
    left: 20%;
    height: 1px;
    background: rgba(56, 189, 248, 0.55);
    transform: scaleX(0);
    transform-origin: center;
    transition: transform 140ms ease, background-color 140ms ease;
}

[data-testid="stTabs"] [data-baseweb="tab"]:not([aria-selected="true"]):hover::after {
    transform: scaleX(1);
}

[data-testid="stTabs"] [data-baseweb="tab"][aria-selected="true"] {
    background: transparent;
    color: #f8fafc;
    font-weight: 700;
}

[data-testid="stTabs"] [data-baseweb="tab"][aria-selected="true"]::after {
    right: 17%;
    left: 17%;
    height: 3px;
    background: var(--accent);
    transform: scaleX(1);
}

[data-testid="stTabs"] [data-baseweb="tab"] p {
    color: inherit !important;
}

[data-testid="stTabs"] [data-baseweb="tab"][aria-selected="true"] p {
    color: #f8fafc !important;
    font-weight: 700 !important;
}

[data-testid="stTabs"] [data-baseweb="tab-highlight"],
[data-testid="stTabs"] [data-baseweb="tab-border"] {
    display: none;
}

[data-testid="stTabs"] [role="tabpanel"] {
    margin-top: 1.65rem;
    padding: 0;
    background: transparent;
    border: none;
    border-radius: 0;
}

[data-testid="stPlotlyChart"] {
    margin: 0.35rem 0 1.75rem;
    padding: 0.35rem;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-chart);
}

.fatigue-summary {
    min-height: 360px;
    margin: 0.35rem 0 1.75rem;
    padding: 1.1rem 0 0.3rem 1.35rem;
    border-left: 1px solid var(--border-strong);
}

.fatigue-summary-title {
    font-family: 'Space Grotesk', sans-serif;
    color: var(--text);
    font-size: 1rem;
    font-weight: 600;
    letter-spacing: -0.02em;
    margin-bottom: 0.85rem;
}

.fatigue-risk-row {
    display: grid;
    grid-template-columns: minmax(0, 1fr) auto;
    gap: 1rem;
    align-items: center;
    padding: 0.7rem 0;
    border-bottom: 1px solid var(--border);
}

.fatigue-risk-label {
    display: flex;
    align-items: center;
    gap: 0.55rem;
    font-family: 'Inter', sans-serif;
    color: var(--text-secondary);
    font-size: 0.78rem;
    font-weight: 600;
}

.fatigue-risk-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    flex: 0 0 auto;
}

.fatigue-risk-dot.low { background: var(--success); }
.fatigue-risk-dot.medium { background: var(--warning); }
.fatigue-risk-dot.high { background: var(--danger); }

.fatigue-risk-values {
    text-align: right;
}

.fatigue-risk-percent {
    font-family: 'Space Grotesk', sans-serif;
    color: var(--text);
    font-size: 1.08rem;
    font-weight: 700;
    line-height: 1.1;
}

.fatigue-risk-count {
    color: var(--subtle);
    font-family: 'Inter', sans-serif;
    font-size: 0.69rem;
    margin-top: 0.18rem;
}

.fatigue-insights {
    display: grid;
    gap: 0.55rem;
    margin-top: 1rem;
}

.fatigue-insight {
    display: flex;
    justify-content: space-between;
    gap: 1rem;
    color: var(--subtle);
    font-family: 'Inter', sans-serif;
    font-size: 0.72rem;
}

.fatigue-insight strong {
    color: var(--text-secondary);
    font-family: 'Inter', sans-serif;
    font-weight: 600;
    text-align: right;
}

[data-testid="stMetric"] {
    background: var(--surface);
    border: 1px solid var(--border-strong);
    padding: 0.8rem;
    border-radius: var(--radius-card);
}

[data-testid="stMetricValue"] {
    font-family: 'Space Grotesk', sans-serif;
    color: var(--text);
}

[data-testid="stMetricLabel"] {
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 600;
}

.review-divider {
    border-top: 1px solid var(--border-strong);
    margin-top: 0;
    padding-top: 1rem;
}

.roster-pagination {
    margin: 0.875rem 0 0.875rem;
    color: var(--muted);
    font-family: 'Inter', sans-serif;
    font-size: 0.74rem;
    line-height: 1.5;
}

.personnel-summary {
    margin-top: 1rem;
    padding: 0.9rem 0.1rem 0;
    border-top: 1px solid var(--border);
}

.personnel-heading {
    margin: 0 0 0.55rem;
    color: var(--text);
    font-family: 'Space Grotesk', sans-serif;
    font-size: 0.95rem;
    font-weight: 600;
    line-height: 1.3;
}

.personnel-total {
    font-family: 'Inter', sans-serif;
    color: var(--text);
    font-size: 1.25rem;
    font-weight: 700;
}

.personnel-label {
    font-family: 'Inter', sans-serif;
    color: var(--muted);
    font-size: 0.69rem;
    margin-left: 0.25rem;
}

.personnel-meta {
    font-family: 'Inter', sans-serif;
    color: var(--subtle);
    font-size: 0.72rem;
    line-height: 1.65;
    margin-top: 0.3rem;
}

[data-testid="stCaptionContainer"] {
    color: var(--muted) !important;
    font-size: 0.74rem !important;
}

[data-testid="stAlert"] {
    border: 1px solid var(--border-strong);
    border-radius: var(--radius-card);
    background: var(--surface-raised);
}

[data-testid="stAlert"] p,
[data-testid="stAlert"] div {
    color: var(--text-secondary);
}

[data-testid="stAlert"] strong {
    color: var(--accent) !important;
    font-family: 'Inter', sans-serif;
    font-weight: 700;
}

[data-testid="stDataFrame"] {
    background: var(--surface);
    border: 1px solid var(--border-strong);
    border-radius: var(--radius-table);
    overflow: hidden;
}

.violation-table-shell,
.recommendation-table-shell {
    max-height: 480px;
    overflow: auto;
    border: 1px solid var(--border-strong);
    border-radius: var(--radius-table);
    background: var(--surface);
}

.violation-table,
.recommendation-table {
    width: 100%;
    border-collapse: separate;
    border-spacing: 0;
    font-family: 'Inter', sans-serif;
    font-size: 0.76rem;
}

.violation-table th,
.recommendation-table th {
    position: sticky;
    top: 0;
    z-index: 2;
    padding: 0.72rem 0.75rem;
    background: var(--surface-raised);
    color: var(--text-secondary);
    border-right: 1px solid var(--border);
    border-bottom: 1px solid var(--border-strong);
    text-align: left;
    font-weight: 600;
    white-space: nowrap;
}

.violation-table td,
.recommendation-table td {
    padding: 0.62rem 0.75rem;
    color: var(--text-secondary);
    background: var(--surface);
    border-right: 1px solid var(--border);
    border-bottom: 1px solid var(--border);
    vertical-align: top;
}

.violation-table tr:nth-child(even) td,
.recommendation-table tr:nth-child(even) td {
    background: #131d2e;
}

.violation-table tr:hover td,
.recommendation-table tr:hover td {
    background: var(--surface-hover);
}

.recommendation-table th:nth-child(1),
.recommendation-table th:nth-child(2),
.recommendation-table th:nth-child(5),
.recommendation-table td:nth-child(1),
.recommendation-table td:nth-child(2),
.recommendation-table td:nth-child(5) {
    white-space: nowrap;
}

.empty-state {
    width: 100%;
    max-width: 960px;
    margin-right: auto;
    margin-left: auto;
    padding: 1.65rem 0 2.5rem;
    border-top: 1px solid var(--border);
    text-align: center;
}

.empty-state-title {
    font-family: 'Space Grotesk', sans-serif;
    color: var(--text);
    font-size: 1.625rem;
    font-weight: 600;
    letter-spacing: -0.025em;
    margin: 0;
}

.empty-state-description {
    font-family: 'Inter', sans-serif;
    max-width: 780px;
    color: var(--text-secondary);
    font-size: 1.0625rem;
    line-height: 1.7;
    margin: 0.7rem auto 0;
}

.empty-state-description strong {
    color: var(--accent);
    font-family: 'Inter', sans-serif;
    font-weight: 700;
}

.empty-state-emphasis {
    color: var(--accent);
    font-family: 'Inter', sans-serif;
    font-weight: 500;
}

@media (max-width: 900px) {
    .block-container { padding: 1.25rem !important; }
    .page-header h1 { font-size: 3rem; }
    .header-chips {
        grid-template-columns: repeat(4, 1fr);
    }
    .meta-chip { min-height: 68px; padding: 0.65rem 0.45rem; }
    .kpi-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .kpi-item { border-bottom: 1px solid var(--border); }
    .fatigue-summary {
        min-height: auto;
        margin-top: 0;
        padding: 1.25rem 0 0;
        border-top: 1px solid var(--border-strong);
        border-left: none;
    }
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
        if t == "pagi":
            return "cell-pagi-2" if val == "Pt2" else "cell-pagi"
        if t == "siang":
            return "cell-siang-2" if val == "St2" else "cell-siang"
        if t == "malam":
            return "cell-malam-2" if val == "Mt2" else "cell-malam"
    if val == "L": return "cell-libur"
    if val == "CT" or val == "CAP": return "cell-cuti"
    if val == "DK": return "cell-diklat"
    if val == "SK": return "cell-sakit"
    return ""

def get_fatigue_level(score):
    if score <= 25: return "Low", "#22c55e"
    elif score <= 45: return "Medium", "#f59e0b"
    else: return "High", "#ef4444"

MONTH_NAMES_ID = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
]

DISPLAY_TO_INTERNAL_TRAFFIC = {
    "Tinggi": "HIGH",
    "Sedang": "MEDIUM",
    "Rendah": "LOW",
}

INTERNAL_TO_DISPLAY_TRAFFIC = {
    internal: display
    for display, internal in DISPLAY_TO_INTERNAL_TRAFFIC.items()
}

RISK_LABELS_ID = {
    "Low": "Rendah",
    "Medium": "Sedang",
    "High": "Tinggi",
    "None": "Tidak ada",
}


def format_period_id(year, month):
    return f"{MONTH_NAMES_ID[month - 1]} {year}"


def apply_traffic_display_change():
    st.session_state.traffic = DISPLAY_TO_INTERNAL_TRAFFIC[
        st.session_state.traffic_display
    ]
    st.session_state.schedule = None
    st.session_state.optimized_schedule = None


def format_kpi_number(value):
    try:
        value = float(value)
        if value >= 1000000:
            return f"{value / 1000000:.1f}M"
        if value >= 1000:
            return f"{value / 1000:.0f}K"
        return f"{value:.0f}"
    except:
        return str(value)
    
def export_schedule_excel(schedule, employees, num_days):
    rows = []

    for emp in employees:
        row = {
            "ID": emp["id"],
            "Initial": emp["initial"],
            "Sector": emp["sector"]
        }

        work_days = 0

        for d in range(num_days):
            val = schedule.get((emp["id"], d), "L")
            row[f"Day_{d+1}"] = val

            if val not in ["L", "CT", "DK", "SK"]:
                work_days += 1

        row["Total_Work_Days"] = work_days
        rows.append(row)

    df = pd.DataFrame(rows)

    output = BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Schedule")

    output.seek(0)
    return output
# ============================================================
# MAIN
# ============================================================
def main():
    # ---- SIDEBAR ----
    with st.sidebar:
        st.markdown("""
        <div class="sidebar-brand">
            <div class="sidebar-brand-name">AIRNAV</div>
            <div class="sidebar-product-name">ATC Scheduling System</div>
        </div>""", unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("### Kontrol Penjadwalan")

        current_traffic = st.session_state.get("traffic", "HIGH")
        if current_traffic not in INTERNAL_TO_DISPLAY_TRAFFIC:
            current_traffic = DISPLAY_TO_INTERNAL_TRAFFIC.get(current_traffic, "HIGH")
            st.session_state.traffic = current_traffic

        if "traffic_display" not in st.session_state:
            st.session_state.traffic_display = INTERNAL_TO_DISPLAY_TRAFFIC[current_traffic]

        traffic_display = st.selectbox(
            "Kategori Trafik",
            list(DISPLAY_TO_INTERNAL_TRAFFIC),
            key="traffic_display",
            on_change=apply_traffic_display_change,
        )
        traffic = DISPLAY_TO_INTERNAL_TRAFFIC[traffic_display]
        st.session_state.traffic = traffic

        num_emp = st.number_input(
            "Jumlah Pegawai",
            min_value=10,
            max_value=1000,
            step=10,
            key="num_employees",
        )

        col_y, col_m = st.columns(2)
        with col_y:
            year = st.number_input("Tahun", 2025, 2030, 2026)
        with col_m:
            month = st.number_input("Bulan", 1, 12, 6)

        num_days, days_info = get_month_info(year, month)
        st.session_state.num_days = num_days
        st.session_state.days_info = days_info

        # Shift Info
        shifts_def = SHIFTS[traffic]

        with st.expander("Informasi Shift"):
            for code, info in shifts_def.items():
                st.markdown(
                    f"**{code}** — {info['label']} "
                    f"({info['start']:.0f}:00-{info['end'] % 24:.0f}:00, {info['hours']}j)"
                )

        st.markdown("---")

        # GENERATE
        if st.button("Generate Jadwal", use_container_width=True, type="primary"):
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
            if st.button("Jalankan Optimasi", use_container_width=True):
                emps_opt = st.session_state.employees
                leave_opt = st.session_state.leave_map or {}
                progress = st.progress(0, text="Memulai Harmony Search...")

                def cb(it, mx, best):
                    progress.progress((it+1)/mx, text=f"Iterasi {it+1}/{mx} | Skor Terbaik: {best:.0f}")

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
            st.success("Jadwal telah dioptimasi.")

        # Stats
        if st.session_state.employees:
            emps = st.session_state.employees
            leave = st.session_state.leave_map or {}
            twr = sum(1 for e in emps if e["sector"] == "TWR")
            app = sum(1 for e in emps if e["sector"] == "APP")
            ct = len(set(k[0] for k, v in leave.items() if v == "CT"))
            dk = len(set(k[0] for k, v in leave.items() if v == "DK"))
            sk = len(set(k[0] for k, v in leave.items() if v == "SK"))

            st.markdown(f"""
            <div class="personnel-summary">
                <div class="personnel-heading">Pegawai</div>
                <div>
                    <span class="personnel-total">{len(emps)}</span>
                    <span class="personnel-label">total pegawai</span>
                </div>
                <div class="personnel-meta">
                    TWR {twr} &nbsp; / &nbsp; APP {app}<br>
                    Cuti {ct} &nbsp; / &nbsp; Diklat {dk} &nbsp; / &nbsp; Sakit {sk}
                </div>
            </div>
            """, unsafe_allow_html=True)

    # ---- HEADER ----
    period = format_period_id(year, month)
    header_status = (
        "Teroptimasi" if st.session_state.optimized_schedule
        else "Awal" if st.session_state.schedule
        else "Belum Dibuat"
    )
    header_staff = (
        len(st.session_state.employees)
        if st.session_state.employees
        else st.session_state.num_employees
    )
    header_status_class = (
        "status-optimized" if st.session_state.optimized_schedule
        else "status-initial"
    )
    traffic_class = f"traffic-{traffic.lower()}"
    active = st.session_state.optimized_schedule or st.session_state.schedule
    summary_html = (
        '<div class="header-chips">'
        f'<div class="meta-chip"><span class="meta-chip-label">Periode</span><span class="meta-chip-value">{period}</span></div>'
        f'<div class="meta-chip {traffic_class}"><span class="meta-chip-label">Trafik</span><span class="meta-chip-value">{INTERNAL_TO_DISPLAY_TRAFFIC[traffic]}</span></div>'
        f'<div class="meta-chip"><span class="meta-chip-label">Pegawai</span><span class="meta-chip-value">{header_staff} pegawai</span></div>'
        f'<div class="meta-chip {header_status_class}"><span class="meta-chip-label">Status</span><span class="meta-chip-value">{header_status}</span></div>'
        '</div>'
    )
    if active:
        header_html = f'<div class="page-header compact">{summary_html}</div>'
    else:
        header_html = (
            '<div class="page-header welcome">'
            '<h1>ATC Operations Command</h1>'
            '<p>Perencanaan personel bulanan, analisis fatigue, dan optimasi jadwal.</p>'
            f'{summary_html}'
            '</div>'
        )
    st.markdown(header_html, unsafe_allow_html=True)

    # ---- ACTIVE SCHEDULE ----
    if active and st.session_state.employees:
        emps = st.session_state.employees
        fatigue = calculate_fatigue(active, traffic, emps, num_days)
        violations = evaluate_hard_constraints(active, traffic, emps, num_days)
        fit = fitness_function(active, traffic, emps, num_days)
        high_fat = sum(1 for s in fatigue.values() if get_fatigue_level(s)[0] == "High")

        st.markdown("""
        <div class="roster-section-heading">
            <div class="roster-title">Jadwal Aktif</div>
            <div class="roster-subtitle">Jadwal personel berdasarkan periode dan kebutuhan operasional yang dipilih.</div>
        </div>
        <div class="roster-filter-label">Filter Jadwal</div>
        """, unsafe_allow_html=True)

        days_info = st.session_state.days_info

        filter_col, page_col, toolbar_spacer, action_col = st.columns([1.2, 0.9, 3.7, 1.15])

        with filter_col:
            sector_filter = st.selectbox(
                "Sektor",
                ["ALL"] + SECTORS,
                key="sector_f",
                format_func=lambda value: "SEMUA" if value == "ALL" else value,
            )

        filtered = emps if sector_filter == "ALL" else [e for e in emps if e["sector"] == sector_filter]
        page_size = 50
        total_pages = max(1, (len(filtered) - 1) // page_size + 1)

        with page_col:
            page = st.number_input("Halaman", 1, total_pages, 1, key="page_grid") - 1

        with action_col:
            excel_file = export_schedule_excel(active, emps, num_days)
            st.download_button(
                label="↓ Export XLSX",
                data=excel_file,
                file_name=f"ATC_Schedule_{traffic}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=False
            )

        status = "Teroptimasi" if st.session_state.optimized_schedule else "Awal"
        status_kpi_class = "status-optimized" if st.session_state.optimized_schedule else "status-initial"
        violation_kpi_class = "semantic-danger" if violations > 0 else "semantic-success"
        fatigue_kpi_class = "semantic-danger" if high_fat > 0 else "semantic-success"
        st.markdown(f"""
        <div class="kpi-strip">
            <div class="kpi-item {status_kpi_class}"><div class="kpi-label">Status jadwal</div><div class="kpi-value">{status}</div></div>
            <div class="kpi-item"><div class="kpi-label">Pegawai</div><div class="kpi-value">{len(emps)}</div></div>
            <div class="kpi-item {violation_kpi_class}"><div class="kpi-label">Pelanggaran aturan</div><div class="kpi-value">{violations}</div></div>
            <div class="kpi-item {fatigue_kpi_class}"><div class="kpi-label">Fatigue tinggi</div><div class="kpi-value">{high_fat}</div></div>
            <div class="kpi-item"><div class="kpi-label">Skor optimasi</div><div class="kpi-value">{format_kpi_number(fit)}</div></div>
        </div>
        """, unsafe_allow_html=True)

        start_i = page * page_size
        page_emps = filtered[start_i:start_i + page_size]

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
        <div class="schedule-shell">
            <table class="schedule-table">{header}{rows}</table>
        </div>
        """, unsafe_allow_html=True)
        st.markdown(
            f'<div class="roster-pagination">Menampilkan {len(page_emps)} dari '
            f'{len(filtered)} pegawai, halaman {page+1} dari {total_pages}</div>',
            unsafe_allow_html=True,
        )

        st.markdown('<div class="review-divider"></div>', unsafe_allow_html=True)

        tab2, tab3, tab4, tab5, tab6 = st.tabs([
            "Analisis Fatigue", "Optimasi", "Rekomendasi", "Pelanggaran", "Metodologi"
        ])

        # ---- TAB 2: FATIGUE ANALYSIS ----
        with tab2:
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
                textfont=dict(family="Inter", size=10),
            ))
            fig.add_hline(y=15, line_dash="dash", line_color="#22c55e",
                         annotation_text="Rendah", annotation_position="top right")
            fig.add_hline(y=30, line_dash="dash", line_color="#f59e0b",
                         annotation_text="Sedang", annotation_position="top right")
            fig.update_layout(
                title="<b>30 Skor Fatigue Tertinggi</b>",
                template="plotly_dark", paper_bgcolor="#111827",
                plot_bgcolor="#111827", height=400,
                font=dict(family="Inter", color="#cbd5e1"),
                title_font=dict(family="Space Grotesk", size=21, color="#f8fafc"),
                xaxis=dict(gridcolor="#2b3a55"),
                yaxis=dict(gridcolor="#2b3a55"),
                xaxis_title="Pegawai", yaxis_title="Skor Fatigue",
            )
            st.plotly_chart(fig, use_container_width=True)

            # Distribution pie
            levels = {"Low": 0, "Medium": 0, "High": 0}
            for s in fatigue.values():
                levels[get_fatigue_level(s)[0]] += 1

            total_fatigue = sum(levels.values())
            percentages = {
                level: (count / total_fatigue * 100 if total_fatigue else 0)
                for level, count in levels.items()
            }
            controllers_requiring_review = levels["Medium"] + levels["High"]
            dominant_risk = max(levels, key=levels.get) if total_fatigue else "None"
            risk_labels = [f"Risiko {RISK_LABELS_ID[level]}" for level in levels]

            chart_col, summary_col = st.columns([1.15, 0.85], gap="large")

            fig2 = go.Figure(go.Pie(
                labels=risk_labels, values=list(levels.values()),
                marker_colors=["#22c55e", "#f59e0b", "#ef4444"],
                hole=0.58,
                sort=False,
                textinfo="percent",
                textposition="inside",
                textfont=dict(family="Space Grotesk", size=15, color="#f8fafc"),
                hovertemplate="<b>%{label}</b><br>%{value} pegawai<br>%{percent}<extra></extra>",
            ))
            fig2.update_layout(
                template="plotly_dark",
                paper_bgcolor="#111827",
                plot_bgcolor="#111827",
                height=360,
                margin=dict(l=28, r=28, t=28, b=28),
                showlegend=False,
                font=dict(family="Inter", color="#cbd5e1"),
                annotations=[dict(
                    text=f"<b>{total_fatigue}</b><br><span style='font-size:11px;color:#94a3b8'>Pegawai</span>",
                    x=0.5, y=0.5, showarrow=False,
                    font=dict(family="Space Grotesk", size=22, color="#f8fafc"),
                    align="center",
                )],
            )

            with chart_col:
                st.plotly_chart(fig2, use_container_width=True)

            with summary_col:
                st.markdown(f"""
                <div class="fatigue-summary">
                    <div class="fatigue-summary-title">Ringkasan Risiko</div>
                    <div class="fatigue-risk-row">
                        <div class="fatigue-risk-label"><span class="fatigue-risk-dot low"></span>Risiko Rendah</div>
                        <div class="fatigue-risk-values">
                            <div class="fatigue-risk-percent">{percentages["Low"]:.0f}%</div>
                            <div class="fatigue-risk-count">{levels["Low"]} Pegawai</div>
                        </div>
                    </div>
                    <div class="fatigue-risk-row">
                        <div class="fatigue-risk-label"><span class="fatigue-risk-dot medium"></span>Risiko Sedang</div>
                        <div class="fatigue-risk-values">
                            <div class="fatigue-risk-percent">{percentages["Medium"]:.0f}%</div>
                            <div class="fatigue-risk-count">{levels["Medium"]} Pegawai</div>
                        </div>
                    </div>
                    <div class="fatigue-risk-row">
                        <div class="fatigue-risk-label"><span class="fatigue-risk-dot high"></span>Risiko Tinggi</div>
                        <div class="fatigue-risk-values">
                            <div class="fatigue-risk-percent">{percentages["High"]:.0f}%</div>
                            <div class="fatigue-risk-count">{levels["High"]} Pegawai</div>
                        </div>
                    </div>
                    <div class="fatigue-insights">
                        <div class="fatigue-insight"><span>Total Pegawai</span><strong>{total_fatigue}</strong></div>
                        <div class="fatigue-insight"><span>Pegawai Perlu Evaluasi</span><strong>{controllers_requiring_review}</strong></div>
                        <div class="fatigue-insight"><span>Kategori Risiko Dominan</span><strong>Risiko {RISK_LABELS_ID[dominant_risk]}</strong></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

        # ---- TAB 3: OPTIMIZATION RESULT ----
        with tab3:
            if st.session_state.optimized_schedule and st.session_state.fitness_history:
                init_fit = fitness_function(st.session_state.schedule, traffic, emps, num_days)
                opt_fit = st.session_state.optimized_fitness
                pct = (init_fit - opt_fit) / init_fit * 100 if init_fit > 0 else 0

                c1, c2, c3 = st.columns(3)
                c1.metric("Sebelum", f"{init_fit:.0f}")
                c2.metric("Sesudah", f"{opt_fit:.0f}")
                c3.metric("Peningkatan", f"{pct:.1f}%")

                # Convergence
                bh = st.session_state.fitness_history
                ah = st.session_state.avg_fitness_history
                fig = go.Figure()
                fig.add_trace(go.Scatter(y=bh, name="Terbaik", line=dict(color="#38bdf8", width=2)))
                fig.add_trace(go.Scatter(y=ah, name="Rata-rata", line=dict(color="#94a3b8", width=1, dash="dot")))
                fig.update_layout(
                    title="Grafik Konvergensi",
                    template="plotly_dark", paper_bgcolor="#111827", plot_bgcolor="#111827",
                    xaxis_title="Iterasi", yaxis_title="Skor optimasi (lebih rendah lebih baik)",
                    height=400, font=dict(family="Inter", color="#cbd5e1"),
                    title_font=dict(family="Space Grotesk", size=18),
                    xaxis=dict(gridcolor="#2b3a55"),
                    yaxis=dict(gridcolor="#2b3a55"),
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
                fig3.add_trace(go.Bar(x=names_b, y=vals_b, name="Sebelum", marker_color="#ef4444"))
                fig3.add_trace(go.Bar(x=names_b, y=vals_a, name="Sesudah", marker_color="#22c55e"))
                fig3.update_layout(
                    title="Perbandingan Fatigue (20 Tertinggi)", barmode="group",
                    template="plotly_dark", paper_bgcolor="#111827", plot_bgcolor="#111827",
                    height=400, font=dict(family="Inter", color="#cbd5e1"),
                    title_font=dict(family="Space Grotesk", size=18),
                    xaxis=dict(gridcolor="#2b3a55"),
                    yaxis=dict(gridcolor="#2b3a55"),
                )
                st.plotly_chart(fig3, use_container_width=True)
            else:
                st.info("Klik **Jalankan Optimasi** pada **panel kiri** untuk memulai Harmony Search.")

        # ---- TAB 4: RECOMMENDATIONS ----
        with tab4:
            recs = []
            for emp in emps:
                eid = emp["id"]
                sc = fatigue.get(eid, 0)
                lvl, _ = get_fatigue_level(sc)
                work_d = sum(1 for d in range(num_days) if active.get((eid, d)) in shifts_def)
                if lvl == "High":
                    recs.append({
                        "ID Pegawai": eid,
                        "Inisial": emp["initial"],
                        "Jenis Rekomendasi": "Fatigue Tinggi",
                        "Detail": f"Skor fatigue {sc}. Kurangi shift malam.",
                        "Prioritas": "Tinggi",
                    })
                if work_d >= num_days * 0.8:
                    recs.append({
                        "ID Pegawai": eid,
                        "Inisial": emp["initial"],
                        "Jenis Rekomendasi": "Beban Kerja Padat",
                        "Detail": f"Bekerja {work_d}/{num_days} hari - terlalu padat.",
                        "Prioritas": "Sedang",
                    })

            if violations > 0:
                recs.insert(0, {
                    "ID Pegawai": "—",
                    "Inisial": "—",
                    "Jenis Rekomendasi": "Pelanggaran Aturan",
                    "Detail": f"Terdapat {violations} pelanggaran aturan wajib. Jalankan optimasi.",
                    "Prioritas": "Tinggi",
                })

            if not recs:
                st.success("Tidak ada rekomendasi kritis - jadwal sudah baik.")
            else:
                recommendation_table = pd.DataFrame(recs).to_html(
                    index=False,
                    classes="recommendation-table",
                    border=0,
                )
                st.markdown(
                    f'<div class="recommendation-table-shell">{recommendation_table}</div>',
                    unsafe_allow_html=True,
                )
        
                # ---- TAB 5: VIOLATION DETAIL ----
        with tab5:
            violation_details = get_violation_details(active, traffic, emps, num_days)

            if not violation_details:
                st.success("Tidak ada pelanggaran aturan wajib pada jadwal aktif.")
            else:
                st.warning(f"Ditemukan {len(violation_details)} pelanggaran aturan wajib.")

                violation_df = pd.DataFrame(violation_details)

                sector_opt = ["ALL"] + sorted(violation_df["Sector"].dropna().unique().tolist())
                selected_sector = st.selectbox(
                    "Filter sektor pelanggaran",
                    sector_opt,
                    format_func=lambda value: "SEMUA" if value == "ALL" else value,
                    key="violation_sector_filter",
                )

                if selected_sector != "ALL":
                    violation_df = violation_df[violation_df["Sector"] == selected_sector]

                display_violation_df = violation_df.rename(columns={
                    "Initial": "Inisial",
                    "Sector": "Sektor",
                    "Day": "Hari",
                    "Shift": "Shift",
                    "Violation": "Pelanggaran",
                }).copy()
                if "Pelanggaran" in display_violation_df:
                    display_violation_df["Pelanggaran"] = (
                        display_violation_df["Pelanggaran"]
                        .str.replace("rest day", "hari istirahat", regex=False)
                    )

                violation_table = display_violation_df.to_html(
                    index=False,
                    classes="violation-table",
                    border=0,
                )
                st.markdown(
                    f'<div class="violation-table-shell">{violation_table}</div>',
                    unsafe_allow_html=True,
                )

        # ---- TAB 6: METHODOLOGY ----
        with tab6:
            st.markdown("""
            **Algoritma yang digunakan:**
            1. **Rule-Based Generator** - Membuat jadwal awal berdasarkan aturan cakupan operasional dan distribusi shift
            2. **Probabilistic Simulation** - Menghasilkan data cuti, diklat, dan sakit secara acak dengan distribusi realistis
            3. **Harmony Search Algorithm** - Mengoptimalkan jadwal menggunakan pendekatan metaheuristik

            **Parameter HSA:** HMS=20, HMCR=0.88, PAR=0.35

            **Penilaian Fatigue:**
            - Shift Pagi: +1 | Siang: +1.5 | Malam: +2.5
            - Dua shift malam berturut-turut: bonus +1.5
            - Kerja >3 hari berturut: +1 per hari
            - Pemulihan saat libur: -0.3 per hari
            """)

            st.markdown("**Aturan Wajib (berdasarkan Fatigue Management 2025-2029):**")
            cons = CONSTRAINTS[traffic]
            st.markdown(f"""
            - Maksimum durasi shift: **{cons['max_shift_hours']}** jam
            - Maksimum jam kerja malam: **{cons['max_night_hours']}** jam
            - Maksimum hari kerja berturut-turut: **{cons['max_consecutive_days']}** hari
            - Maksimum jam kerja per minggu: **{cons['max_weekly_hours']}** jam
            - Waktu istirahat antarshift: minimum **11** jam
            - Setelah 1 shift malam: istirahat **30** jam
            - Setelah 2 shift malam: istirahat **54** jam
            """)

    else:
        # Empty schedule state
        st.markdown("""
        <div class="empty-state">
            <div class="empty-state-title">Belum Ada Jadwal Operasional</div>
            <div class="empty-state-description">
                Pilih parameter operasional pada <span class="empty-state-emphasis">panel kiri</span>, lalu klik tombol <strong>Generate Jadwal</strong> untuk memulai.
            </div>
        </div>
        """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
