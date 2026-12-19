"""Application 4: Digital & Analog Clock Simulator (Modulo 12, 24, and 60)."""

from __future__ import annotations

from typing import Any, Dict

from mathematics.common import ValidationError, build_response, parse_int


def calculate_clock(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Compute resulting time after adding hours and minutes in 12-hour or 24-hour mode
    using exact modulo 60 (minutes) and modulo 12 / 24 (hours).
    """
    mode = str(data.get("mode", "12")).strip()
    if mode not in {"12", "24"}:
        raise ValidationError("Clock mode must be '12' or '24'.")
    hour_mod = int(mode)

    start_hour = parse_int(data.get("start_hour"), "start_hour")
    start_min = parse_int(data.get("start_min", 0), "start_min")
    add_hours = parse_int(data.get("add_hours", 0), "add_hours")
    add_mins = parse_int(data.get("add_mins", 0), "add_mins")

    if not (0 <= start_min <= 59):
        raise ValidationError(f"Starting minutes must be between 0 and 59 (got {start_min}).")
    if hour_mod == 12 and not (1 <= start_hour <= 12):
        raise ValidationError(f"In 12-hour mode, starting hour must be between 1 and 12 (got {start_hour}).")
    if hour_mod == 24 and not (0 <= start_hour <= 23):
        raise ValidationError(f"In 24-hour mode, starting hour must be between 0 and 23 (got {start_hour}).")

    total_raw_mins = start_min + add_mins
    carry_hours, final_min = divmod(total_raw_mins, 60)

    raw_hour_sum = start_hour + add_hours + carry_hours
    cycles_completed, hour_rem = divmod(raw_hour_sum, hour_mod)

    if hour_mod == 12:
        final_hour = 12 if hour_rem == 0 else hour_rem
        # Adjust completed cycles so e.g. 10 -> 12 doesn't misreport
        display_start = f"{start_hour:02d}:{start_min:02d}"
        display_final = f"{final_hour:02d}:{final_min:02d}"
    else:
        final_hour = hour_rem
        display_start = f"{start_hour:02d}:{start_min:02d}"
        display_final = f"{final_hour:02d}:{final_min:02d}"

    steps = [
        f"Mode: {hour_mod}-hour clock. Starting time: {display_start}.",
        f"Add {add_hours} hour(s) and {add_mins} minute(s).",
        f"Minute arithmetic (mod 60): {start_min} + {add_mins} = {total_raw_mins} = {carry_hours} × 60 + {final_min}.",
        f"  → Final minutes = {final_min:02d}, hour carry-over = {carry_hours}.",
        f"Hour arithmetic (mod {hour_mod}): {start_hour} + {add_hours} + {carry_hours} = {raw_hour_sum}.",
        f"  → {raw_hour_sum} mod {hour_mod} = {hour_rem}" + (f" (displayed as 12 on a 12-hour dial)" if hour_mod == 12 and hour_rem == 0 else "") + ".",
        f"Resulting time: {display_final} ({abs(cycles_completed)} full {hour_mod}-hour cycle(s) crossed).",
    ]

    real_life = {
        "title": f"Timekeeping, Flight Timetables & Real-Time Clocks (Mod {hour_mod} & Mod 60)",
        "application": "Calculating arrival times across midnight/noon boundaries and scheduling timed tasks",
        "example": (
            f"Starting at {display_start} and adding {add_hours}h {add_mins}m wraps minutes modulo 60 to {final_min:02d} "
            f"(carrying {carry_hours}h) and wraps hours modulo {hour_mod} to {final_hour:02d}, giving {display_final}."
        ),
        "why_useful": (
            "Clock arithmetic is the classic physical model of modular arithmetic: carry-over is the quotient and dial reading is the remainder."
        ),
        "cs_engineering_connection": (
            "Used in embedded RTC chips, Unix epoch time conversion (seconds mod 60, minutes mod 60, hours mod 24), and airline ETA calculators."
        ),
    }

    return build_response(
        topic=f"Digital Clock Simulator (Modulo {hour_mod} & 60)",
        inputs={
            "mode": mode,
            "start_hour": start_hour,
            "start_min": start_min,
            "add_hours": add_hours,
            "add_mins": add_mins,
        },
        result={
            "primary": display_final,
            "summary": f"{display_start} + {add_hours}h {add_mins}m = {display_final} ({hour_mod}h mode)",
            "final_hour": final_hour,
            "final_min": final_min,
            "carry_hours": carry_hours,
            "cycles_completed": cycles_completed,
            "formatted": display_final,
        },
        formula=f"Minutes = (m₀ + Δm) mod 60;  Hours = (h₀ + Δh + ⌊(m₀ + Δm)/60⌋) mod {hour_mod}",
        steps=steps,
        explanation=(
            f"Minutes wrap every 60 units (yielding {final_min:02d} with carry {carry_hours}), and hours wrap every "
            f"{hour_mod} units (yielding {final_hour:02d})."
        ),
        real_life=real_life,
        simulation={
            "mode": "clock_hands",
            "hour_mod": hour_mod,
            "start_hour": start_hour,
            "start_min": start_min,
            "final_hour": final_hour,
            "final_min": final_min,
            "total_delta_minutes": add_hours * 60 + add_mins,
        },
        related_concepts=[
            "Modular Arithmetic (mod 12, 24, 60)",
            "Calendar Weekday Arithmetic (mod 7)",
            "Carry Propagation in Radix Systems",
        ],
    )
