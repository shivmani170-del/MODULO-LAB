"""Application 5: Employee Shift Scheduling Rotation (Modulo k, default 3)."""

from __future__ import annotations

from typing import Any, Dict, List

from mathematics.common import ValidationError, build_response, parse_int


def _parse_shift_names(raw: Any) -> List[str]:
    if raw is None or raw == "":
        return ["Morning", "Evening", "Night"]
    if isinstance(raw, str):
        names = [s.strip() for s in raw.split(",") if s.strip()]
    elif isinstance(raw, list):
        names = [str(s).strip() for s in raw if str(s).strip()]
    else:
        raise ValidationError("Shift names must be a comma-separated string or list.")
    if len(names) < 2:
        raise ValidationError("Provide at least 2 shift names (e.g. Morning, Evening, Night).")
    if len(names) > 7:
        raise ValidationError("Provide at most 7 shift names.")
    return names


def calculate_scheduling(data: Dict[str, Any]) -> Dict[str, Any]:
    """Generate a cyclic modulo-k employee shift rotation schedule."""
    employees = parse_int(data.get("employees", 3), "employees")
    days = parse_int(data.get("days", 7), "days")
    start_shift = parse_int(data.get("start_shift", 0), "start_shift")
    shift_names = _parse_shift_names(data.get("shift_names"))
    k = len(shift_names)

    if not (1 <= employees <= 20):
        raise ValidationError("Employee count must be between 1 and 20.")
    if not (1 <= days <= 31):
        raise ValidationError("Number of days must be between 1 and 31.")
    if not (0 <= start_shift < k):
        raise ValidationError(f"Starting shift index must be between 0 and {k - 1}.")

    # Schedule matrix: employee e on day d gets shift (start_shift + e + d) mod k
    schedule: List[Dict[str, Any]] = []
    shift_counts = {name: 0 for name in shift_names}

    for emp_idx in range(employees):
        emp_shifts: List[Dict[str, Any]] = []
        for day_idx in range(days):
            shift_idx = (start_shift + emp_idx + day_idx) % k
            sname = shift_names[shift_idx]
            shift_counts[sname] += 1
            emp_shifts.append({
                "day": day_idx + 1,
                "shift_index": shift_idx,
                "shift_name": sname,
            })
        schedule.append({
            "employee": f"Employee {emp_idx + 1}",
            "shifts": emp_shifts,
        })

    final_day_emp1 = schedule[0]["shifts"][-1]["shift_name"]
    steps = [
        f"Shift cycle length k = {k}: {', '.join(f'{i}={name}' for i, name in enumerate(shift_names))}.",
        f"Parameters: {employees} employee(s), {days} day(s), starting shift index = {start_shift} ({shift_names[start_shift]}).",
        f"Assignment rule: Shift(employee e, day d) = (start_shift + e + d) mod {k}.",
        f"Example — Employee 1 starts on {shift_names[start_shift]} (Day 1) and rotates to {final_day_emp1} on Day {days} (({start_shift} + 0 + {days - 1}) mod {k} = {(start_shift + days - 1) % k}).",
        f"Workload distribution across {employees * days} total shift slots: " + ", ".join(f"{name}: {cnt}" for name, cnt in shift_counts.items()) + ".",
    ]

    real_life = {
        "title": f"Hospital, Manufacturing & Support Center Rostering (Modulo {k})",
        "application": "Equitable cyclic rotation of staff across continuous multi-shift operations",
        "example": (
            f"Rotating {employees} staff member(s) across {k} shifts ({' → '.join(shift_names)}) over {days} day(s) "
            f"assigns {employees * days} slots deterministically via (start + e + d) mod {k}, balancing shifts as "
            + ", ".join(f"{name}={cnt}" for name, cnt in shift_counts.items())
            + "."
        ),
        "why_useful": (
            "Staggering each employee by +1 modulo k guarantees shift coverage every day while fairly rotating undesirable night/weekend shifts."
        ),
        "cs_engineering_connection": (
            "Used in workforce rostering software, round-robin server load balancing, and multi-core CPU task scheduling."
        ),
    }

    return build_response(
        topic=f"Employee Shift Scheduling (Modulo {k})",
        inputs={
            "employees": employees,
            "days": days,
            "start_shift": start_shift,
            "shift_names": shift_names,
        },
        result={
            "primary": f"{employees} × {days} Schedule (Mod {k})",
            "summary": f"{employees} employees rotated across {k} shifts for {days} days",
            "modulus": k,
            "shift_names": shift_names,
            "schedule": schedule,
            "shift_counts": shift_counts,
        },
        formula=f"Shift(e, d) = (start_shift + e + d) mod {k}",
        steps=steps,
        explanation=(
            f"Every employee advances one slot per day through the {k}-shift ring ({' → '.join(shift_names)}), "
            f"while staggering adjacent employees keeps coverage balanced."
        ),
        real_life=real_life,
        simulation={
            "mode": "shift_rotation",
            "employees": employees,
            "days": days,
            "modulus": k,
            "shift_names": shift_names,
            "schedule": schedule,
        },
        related_concepts=[
            "Modular Arithmetic (mod 3 / mod k)",
            "Round-Robin Scheduling",
            "Chinese Remainder Theorem (multi-cycle overlap)",
        ],
    )
