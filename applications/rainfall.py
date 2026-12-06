"""Application 3: Rainfall and Monsoon Historical Data Analysis (NumPy + Matplotlib + Mod 12)."""

from __future__ import annotations

import base64
import csv
import io
from typing import Any, Dict, List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from mathematics.common import ValidationError, build_response

MONTHS = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]
FULL_MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]

SAMPLE_RAINFALL: Dict[str, Dict[str, Any]] = {
    "bengaluru": {
        "label": "Bengaluru (Typical Monthly Average, mm)",
        "values": [2.0, 6.0, 15.0, 46.0, 108.0, 88.0, 112.0, 146.0, 195.0, 168.0, 62.0, 14.0],
    },
    "mumbai": {
        "label": "Mumbai (Typical Monthly Monsoon Pattern, mm)",
        "values": [1.0, 1.0, 0.5, 1.5, 18.0, 523.0, 799.0, 530.0, 312.0, 65.0, 12.0, 2.0],
    },
    "india_avg": {
        "label": "All-India Representative Pattern (mm)",
        "values": [17.0, 23.0, 30.0, 39.0, 62.0, 165.0, 285.0, 255.0, 173.0, 76.0, 30.0, 16.0],
    },
}

RAINFALL_DISCLAIMER = (
    "Historical Data Analysis Notice: This module computes descriptive statistics and recurring modulo-12 calendar "
    "summaries from historical or user-entered rainfall records; it is NOT a meteorological weather forecast."
)


def _parse_rainfall_values(data: Dict[str, Any]) -> Tuple[List[float], str]:
    preset = data.get("preset")
    csv_text = data.get("csv_text")
    values = data.get("values")

    source_label = "Custom Monthly Input (mm)"
    if isinstance(preset, str) and preset.strip().lower() in SAMPLE_RAINFALL:
        entry = SAMPLE_RAINFALL[preset.strip().lower()]
        nums = [float(v) for v in entry["values"]]
        source_label = entry["label"]
        return nums, source_label

    if isinstance(csv_text, str) and csv_text.strip():
        reader = csv.reader(io.StringIO(csv_text.strip()))
        extracted: List[float] = []
        for row in reader:
            for cell in row:
                cell_s = cell.strip()
                if not cell_s:
                    continue
                try:
                    extracted.append(float(cell_s))
                except ValueError:
                    # Skip header labels like "Month" or "Jan"
                    continue
        if len(extracted) < 12:
            raise ValidationError(
                f"CSV data must contain at least 12 numeric monthly rainfall values (found {len(extracted)})."
            )
        nums = extracted[:12]
        source_label = "Uploaded CSV (first 12 monthly records, mm)"
    elif isinstance(values, list):
        if len(values) != 12:
            raise ValidationError(f"Exactly 12 monthly rainfall values are required (received {len(values)}).")
        nums = []
        for idx, v in enumerate(values):
            try:
                val = float(v)
            except (TypeError, ValueError) as exc:
                raise ValidationError(f"Invalid rainfall value for {FULL_MONTHS[idx]}: '{v}'.") from exc
            nums.append(val)
    else:
        raise ValidationError("Provide 12 monthly rainfall values, a preset name, or CSV data.")

    for idx, val in enumerate(nums):
        if not np.isfinite(val) or val < 0:
            raise ValidationError(f"Rainfall for {FULL_MONTHS[idx]} must be a non-negative finite number (got {val}).")
    return nums, source_label


def _render_matplotlib_png(nums: List[float], source_label: str) -> str:
    """Generate a dark-themed Matplotlib bar chart encoded as base64 PNG."""
    fig, ax = plt.subplots(figsize=(8.2, 3.4), dpi=120)
    fig.patch.set_facecolor("#0b1224")
    ax.set_facecolor("#0f172a")

    colors = [
        "#38bdf8" if m in (0, 1, 11) else "#a855f7" if m in (2, 3, 4) else "#22d3ee" if m in (5, 6, 7, 8) else "#60a5fa"
        for m in range(12)
    ]
    ax.bar(MONTHS, nums, color=colors, edgecolor="#e2e8f0", linewidth=0.4)
    ax.set_title(source_label, color="#e2e8f0", fontsize=11, pad=10)
    ax.set_ylabel("Rainfall (mm)", color="#94a3b8", fontsize=9)
    ax.tick_params(colors="#cbd5e1", labelsize=8.5)
    ax.grid(axis="y", color="#1e293b", linestyle="--", linewidth=0.7)
    for spine in ax.spines.values():
        spine.set_color("#334155")

    buf = io.BytesIO()
    fig.tight_layout()
    fig.savefig(buf, format="png", facecolor=fig.get_facecolor())
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def analyze_rainfall(data: Dict[str, Any]) -> Dict[str, Any]:
    """Perform Python/NumPy statistical and modulo-12 seasonal rainfall analysis."""
    nums, source_label = _parse_rainfall_values(data)
    arr = np.array(nums, dtype=float)

    annual_total = float(np.sum(arr))
    average = float(np.mean(arr))
    max_val = float(np.max(arr))
    min_val = float(np.min(arr))
    wettest_idx = int(np.argmax(arr))
    driest_idx = int(np.argmin(arr))

    wettest_month = FULL_MONTHS[wettest_idx]
    driest_month = FULL_MONTHS[driest_idx]

    monthly_diffs = [0.0] + [round(float(arr[i] - arr[i - 1]), 2) for i in range(1, 12)]
    percentages = [
        round((float(v) / annual_total * 100.0), 2) if annual_total > 0 else 0.0
        for v in arr
    ]

    # India-standard seasonal grouping using month indices mod 12
    winter_total = round(float(arr[[11, 0, 1]].sum()), 2)       # Dec, Jan, Feb
    summer_total = round(float(arr[[2, 3, 4]].sum()), 2)        # Mar, Apr, May
    monsoon_total = round(float(arr[[5, 6, 7, 8]].sum()), 2)    # Jun, Jul, Aug, Sep
    autumn_total = round(float(arr[[9, 10]].sum()), 2)          # Oct, Nov

    seasonal_totals = {
        "Winter (Dec–Feb)": winter_total,
        "Summer / Pre-Monsoon (Mar–May)": summer_total,
        "Monsoon (Jun–Sep)": monsoon_total,
        "Post-Monsoon / Autumn (Oct–Nov)": autumn_total,
    }

    # Demonstrate modulo-12 recurring index across multi-year horizon (e.g. month k mod 12)
    sample_month_offset = 18  # e.g., 18 months from January -> July (index 6)
    recurring_idx = (wettest_idx + 12) % 12
    plot_b64 = _render_matplotlib_png(nums, source_label)

    table_rows = [
        {
            "month_num": idx + 1,
            "month": FULL_MONTHS[idx],
            "short": MONTHS[idx],
            "rainfall_mm": round(nums[idx], 2),
            "diff_prev_mm": monthly_diffs[idx],
            "share_pct": percentages[idx],
        }
        for idx in range(12)
    ]

    monsoon_pct = round((monsoon_total / annual_total * 100.0), 1) if annual_total > 0 else 0.0

    steps = [
        f"Dataset: {source_label} (12 monthly values in mm).",
        f"Annual total = Σ rᵢ = {annual_total:.2f} mm; Monthly mean = {annual_total:.2f} / 12 = {average:.2f} mm.",
        f"Wettest month: {wettest_month} ({max_val:.2f} mm, {percentages[wettest_idx]:.2f}% of annual total).",
        f"Driest month: {driest_month} ({min_val:.2f} mm, {percentages[driest_idx]:.2f}% of annual total).",
        (
            f"Seasonal totals (grouped mod 12): Winter = {winter_total:.2f} mm, Summer = {summer_total:.2f} mm, "
            f"Monsoon = {monsoon_total:.2f} mm ({monsoon_pct}%), Post-Monsoon = {autumn_total:.2f} mm."
        ),
        (
            f"Modulo-12 recurrence: Month index k across multi-year records maps via (k - 1) mod 12, "
            f"so wettest month {wettest_month} (index {wettest_idx}) recurs at {wettest_idx + 12} mod 12 = {recurring_idx}."
        ),
    ]

    real_life = {
        "title": "Water Resource Planning, Reservoir Management & Agricultural Hydrology",
        "application": "Analyzing seasonal concentration and historical monthly water availability",
        "example": (
            f"In this {annual_total:.1f} mm annual record, {wettest_month} contributes {max_val:.1f} mm "
            f"({percentages[wettest_idx]:.1f}%), and the 4-month Monsoon window (Jun–Sep) accounts for "
            f"{monsoon_total:.1f} mm ({monsoon_pct}%). Indexing multi-year timestamps modulo 12 aggregates every "
            f"{wettest_month} across decades into a single cyclic profile. " + RAINFALL_DISCLAIMER
        ),
        "why_useful": (
            "Quantifying seasonal skewness guides reservoir storage, urban drainage sizing, and crop-sowing calendars."
        ),
        "cs_engineering_connection": (
            "Uses NumPy vectorized arrays, Matplotlib plotting, CSV ingestion, and modulo-12 periodic grouping in climate data pipelines."
        ),
    }

    return build_response(
        topic="Rainfall & Monsoon Historical Analysis",
        inputs={"source": source_label, "values": [round(v, 2) for v in nums]},
        result={
            "primary": f"{annual_total:.1f} mm/yr",
            "summary": f"Total: {annual_total:.1f} mm | Avg: {average:.1f} mm | Wettest: {wettest_month} ({max_val:.1f} mm)",
            "annual_total": round(annual_total, 2),
            "average": round(average, 2),
            "max_rainfall": round(max_val, 2),
            "min_rainfall": round(min_val, 2),
            "wettest_month": wettest_month,
            "driest_month": driest_month,
            "seasonal_totals": seasonal_totals,
            "table": table_rows,
            "matplotlib_png_base64": plot_b64,
            "disclaimer": RAINFALL_DISCLAIMER,
        },
        formula="Annual Total = Σ rᵢ,  Monthly Mean = (Σ rᵢ)/12,  Year-Cycle Index = (m - 1) mod 12",
        steps=steps,
        explanation=(
            f"Annual rainfall totals {annual_total:.2f} mm (mean {average:.2f} mm/month), peaking in {wettest_month} "
            f"({max_val:.2f} mm) and reaching a low in {driest_month} ({min_val:.2f} mm)."
        ),
        real_life=real_life,
        simulation={
            "mode": "rainfall_bars",
            "labels": MONTHS,
            "full_labels": FULL_MONTHS,
            "values": [round(v, 2) for v in nums],
            "seasonal_totals": seasonal_totals,
            "wettest_idx": wettest_idx,
            "driest_idx": driest_idx,
            "sample_offset_mod12": (wettest_idx + sample_month_offset) % 12,
        },
        related_concepts=[
            "Seasonal Cycle Simulator (mod 12)",
            "Modulo-12 Periodic Time Series",
            "NumPy Statistical Aggregation",
        ],
    )
