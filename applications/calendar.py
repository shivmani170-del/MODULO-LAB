"""Application 1: Calendar and Weekday Calculator (Modulo 7 & Python datetime)."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any, Dict

from mathematics.common import ValidationError, build_response, parse_int

WEEKDAYS = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]


def _resolve_weekday(raw: Any) -> int:
    if isinstance(raw, int) and 0 <= raw <= 6:
        return raw
    if isinstance(raw, str):
        text = raw.strip()
        if text.isdigit():
            idx = int(text)
            if 0 <= idx <= 6:
                return idx
        for idx, name in enumerate(WEEKDAYS):
            if name.lower() == text.lower():
                return idx
    raise ValidationError(f"Invalid weekday '{raw}'. Choose Monday–Sunday or index 0–6.")


def calculate_calendar(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Calculate future or previous weekday modulo 7, and optionally compute exact
    calendar date using Python's datetime.date + timedelta.
    """
    direction = str(data.get("direction", "future")).strip().lower()
    if direction not in {"future", "past"}:
        raise ValidationError("Direction must be 'future' or 'past'.")

    days = parse_int(data.get("days"), "days")
    if days < 0:
        raise ValidationError("Number of days must be non-negative (use direction='past' to go backward).")

    start_date_str = (data.get("start_date") or "").strip() if isinstance(data.get("start_date"), str) else ""
    start_date_obj: date | None = None
    target_date_obj: date | None = None

    if start_date_str:
        try:
            start_date_obj = date.fromisoformat(start_date_str)
        except ValueError as exc:
            raise ValidationError(f"Invalid ISO date '{start_date_str}'. Expected YYYY-MM-DD.") from exc
        start_idx = start_date_obj.weekday()  # Monday=0 .. Sunday=6
    else:
        start_idx = _resolve_weekday(data.get("start_day", "Monday"))

    signed_days = days if direction == "future" else -days
    complete_weeks = days // 7
    remaining_days = days % 7
    result_idx = (start_idx + signed_days) % 7

    start_name = WEEKDAYS[start_idx]
    result_name = WEEKDAYS[result_idx]

    if start_date_obj is not None:
        target_date_obj = start_date_obj + timedelta(days=signed_days)

    op_word = "after" if direction == "future" else "before"
    sign_str = "+" if direction == "future" else "-"

    steps = [
        f"Starting weekday: {start_name} (index {start_idx} in 0..6).",
        f"Offset: {days} days ({direction}).",
        f"Decompose into complete weeks: {days} = 7 × {complete_weeks} + {remaining_days}.",
        f"Modulo 7 calculation: ({start_idx} {sign_str} {days}) mod 7 = {result_idx}.",
        f"Weekday index {result_idx} corresponds to {result_name}.",
    ]
    if start_date_obj is not None and target_date_obj is not None:
        steps.append(
            f"Exact Python datetime verification: {start_date_obj.isoformat()} {sign_str} {days} days = "
            f"{target_date_obj.isoformat()} ({target_date_obj.strftime('%A')})."
        )

    summary = f"{days} days {op_word} {start_name} is {result_name}"
    if target_date_obj is not None:
        summary += f" ({target_date_obj.isoformat()})"

    real_life = {
        "title": "Calendar Scheduling, Billing Cycles & Perpetual Date Math",
        "application": "Projecting due dates, payroll days, exam timetables, and recurring weekly events",
        "example": (
            f"If an event starts on {start_name}"
            + (f" ({start_date_obj.isoformat()})" if start_date_obj else "")
            + f", {days} days {op_word} equals {complete_weeks} complete week(s) plus {remaining_days} remaining day(s), "
            f"landing on {result_name}"
            + (f" ({target_date_obj.isoformat()})." if target_date_obj else ".")
        ),
        "why_useful": (
            "Modulo 7 eliminates counting day-by-day across months or years: every multiple of 7 preserves the weekday."
        ),
        "cs_engineering_connection": (
            "Used in Python/OS datetime libraries, Zeller's congruence, ISO-8601 week calendars, and cron weekday triggers."
        ),
    }

    return build_response(
        topic="Calendar & Weekday Calculator (Modulo 7)",
        inputs={
            "start_day": start_name,
            "start_index": start_idx,
            "days": days,
            "direction": direction,
            "start_date": start_date_obj.isoformat() if start_date_obj else None,
        },
        result={
            "primary": result_name,
            "summary": summary,
            "result_day": result_name,
            "result_index": result_idx,
            "complete_weeks": complete_weeks,
            "remaining_days": remaining_days,
            "target_date": target_date_obj.isoformat() if target_date_obj else None,
        },
        formula="Result Day = (Start Index ± Days) mod 7",
        steps=steps,
        explanation=(
            f"Because a week has 7 days, shifting by {days} days is equivalent modulo 7 to shifting by just "
            f"{remaining_days} day(s) {'forward' if direction == 'future' else 'backward'}."
        ),
        real_life=real_life,
        simulation={
            "mode": "weekday_wheel",
            "start_index": start_idx,
            "days": signed_days,
            "complete_weeks": complete_weeks,
            "remaining_days": remaining_days,
            "result_index": result_idx,
            "labels": WEEKDAYS,
        },
        related_concepts=[
            "Modular Arithmetic (mod 7)",
            "Digital Clock Arithmetic (mod 12 / 24)",
            "Zeller's Congruence",
        ],
    )
