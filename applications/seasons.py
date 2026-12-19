"""Application 2: Seasonal Cycle Simulator (Modulo 12 Calendar Cycle)."""

from __future__ import annotations

from typing import Any, Dict, List

from mathematics.common import ValidationError, build_response, parse_int

MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]

SEASON_PROFILES: Dict[str, Dict[int, str]] = {
    "india": {
        12: "Winter", 1: "Winter", 2: "Winter",
        3: "Summer", 4: "Summer", 5: "Summer",
        6: "Monsoon / Rainy", 7: "Monsoon / Rainy", 8: "Monsoon / Rainy", 9: "Monsoon / Rainy",
        10: "Autumn / Post-Monsoon", 11: "Autumn / Post-Monsoon",
    },
    "temperate": {
        12: "Winter", 1: "Winter", 2: "Winter",
        3: "Spring", 4: "Spring", 5: "Spring",
        6: "Summer", 7: "Summer", 8: "Summer",
        9: "Autumn", 10: "Autumn", 11: "Autumn",
    },
}

SEASON_DISCLAIMER = (
    "Note: This is a seasonal calendar-cycle demonstration using modulo 12 month arithmetic, NOT meteorological weather forecasting. "
    "Actual rain, temperature, and monsoon onset depend on atmospheric physics and climate dynamics."
)


def _resolve_month(raw: Any) -> int:
    if isinstance(raw, int) and 1 <= raw <= 12:
        return raw
    if isinstance(raw, str):
        text = raw.strip()
        if text.isdigit():
            m = int(text)
            if 1 <= m <= 12:
                return m
        for idx, name in enumerate(MONTHS, start=1):
            if name.lower() == text.lower() or name[:3].lower() == text.lower():
                return idx
    raise ValidationError(f"Invalid month '{raw}'. Use 1–12 or month name.")


def calculate_seasons(data: Dict[str, Any]) -> Dict[str, Any]:
    """Compute future month and approximate seasonal calendar phase modulo 12."""
    start_month = _resolve_month(data.get("start_month", 1))
    add_months = parse_int(data.get("additional_months"), "additional_months")
    if add_months < 0:
        raise ValidationError("Additional months must be non-negative (≥ 0).")

    profile_key = str(data.get("profile", "india")).strip().lower()
    custom_map = data.get("custom_seasons")

    if profile_key == "custom" and isinstance(custom_map, dict):
        season_map: Dict[int, str] = {}
        for m in range(1, 13):
            val = str(custom_map.get(str(m), custom_map.get(m, "Season"))).strip() or "Season"
            season_map[m] = val
    elif profile_key in SEASON_PROFILES:
        season_map = SEASON_PROFILES[profile_key]
    else:
        raise ValidationError("Seasonal profile must be 'india', 'temperate', or 'custom'.")

    total_zero_based = (start_month - 1) + add_months
    complete_years, rem_months = divmod(total_zero_based, 12)
    future_month = rem_months + 1

    start_name = MONTHS[start_month - 1]
    future_name = MONTHS[future_month - 1]
    start_season = season_map[start_month]
    future_season = season_map[future_month]

    steps = [
        f"Starting month: {start_name} (month {start_month}, calendar phase: {start_season}).",
        f"Advance by {add_months} month(s).",
        f"Apply 1-indexed modulo 12 formula: ((start_month - 1 + additional_months) mod 12) + 1",
        f"  = (({start_month} - 1 + {add_months}) mod 12) + 1 = ({total_zero_based} mod 12) + 1 = {rem_months} + 1 = {future_month}.",
        f"Complete 12-month calendar cycles passed: {complete_years} year(s) (offset {add_months % 12} months from start).",
        f"Resulting month: {future_name} (month {future_month}) → approximate calendar phase: {future_season}.",
    ]

    real_life = {
        "title": "Agricultural Planning, Academic Terms & Annual Budget Cycles (Modulo 12)",
        "application": "Mapping multi-month project timelines onto recurring annual calendar phases",
        "example": (
            f"Starting in {start_name} ({start_season}) and projecting {add_months} months ahead crosses "
            f"{complete_years} annual cycle(s) and lands in {future_name} ({future_season} under the {profile_key.title()} calendar profile). "
            + SEASON_DISCLAIMER
        ),
        "why_useful": (
            "1-based modulo 12 arithmetic cleanly wraps any month horizon onto the 12-month annual wheel without off-by-one errors."
        ),
        "cs_engineering_connection": (
            "Used in ERP fiscal-quarter projections, seasonal inventory planning, and periodic time-series indexing."
        ),
    }

    wheel_months: List[Dict[str, Any]] = [
        {"month": m, "name": MONTHS[m - 1][:3], "full_name": MONTHS[m - 1], "season": season_map[m]}
        for m in range(1, 13)
    ]

    return build_response(
        topic="Seasonal Cycle Simulator (Modulo 12)",
        inputs={
            "start_month": start_month,
            "start_month_name": start_name,
            "additional_months": add_months,
            "profile": profile_key,
        },
        result={
            "primary": f"{future_name} ({future_season})",
            "summary": f"{start_name} + {add_months} months → {future_name} [{future_season}]",
            "future_month": future_month,
            "future_month_name": future_name,
            "future_season": future_season,
            "complete_years": complete_years,
            "disclaimer": SEASON_DISCLAIMER,
        },
        formula="Future Month = ((start_month - 1 + additional_months) mod 12) + 1",
        steps=steps,
        explanation=(
            f"Because calendar months repeat every 12 months, adding {add_months} months to {start_name} advances "
            f"{add_months % 12} position(s) around the 12-month ring to {future_name} ({future_season})."
        ),
        real_life=real_life,
        simulation={
            "mode": "season_wheel",
            "start_month": start_month,
            "additional_months": add_months,
            "future_month": future_month,
            "months": wheel_months,
        },
        related_concepts=[
            "Modular Arithmetic (mod 12)",
            "Rainfall & Monsoon Data Analysis",
            "Periodic Time-Series Indexing",
        ],
    )
