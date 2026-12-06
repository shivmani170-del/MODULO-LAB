"""Module 1: Introduction to Modular Arithmetic (division, add, sub, mul, pow)."""

from __future__ import annotations

from typing import Any, Dict, List

from .common import (
    ValidationError,
    build_response,
    mod_pow_steps,
    parse_int,
    validate_modulus,
)

WEEKDAYS = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]
MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]


def _dynamic_real_life_modular(operation: str, a: int, b: int | None, n: int, q: int, r: int) -> Dict[str, str]:
    """Generate a dynamic real-life application matching the modulus and operation."""
    if operation == "pow":
        return {
            "title": "Public-Key Cryptography & Modular Exponentiation (RSA / Diffie-Hellman)",
            "application": "Efficient cryptographic exponentiation in secure digital communications",
            "example": (
                f"Computing {a}^{b} directly produces a huge integer before reduction, whereas modular "
                f"exponentiation keeps every intermediate value strictly below {n}, yielding {a}^{b} mod {n} = {r}. "
                f"In RSA encryption, messages are transformed with C = M^e mod n using this exact remainder step."
            ),
            "why_useful": (
                "Without modular reduction at every squaring and multiplication step, cryptographic powers "
                "would overflow memory or take impractical time."
            ),
            "cs_engineering_connection": (
                "Used in TLS/HTTPS key exchange (Diffie-Hellman), RSA digital signatures, and modular hashing."
            ),
        }

    if n == 7:
        start_day = "Monday"
        target_day = WEEKDAYS[r % 7]
        delta = a if operation == "mod" else (a + b if operation == "add" else (a - b if operation == "sub" else a * b))
        return {
            "title": "Calendar & Weekday Calculations (Modulo 7)",
            "application": "Determining future or past weekdays across repeating 7-day weeks",
            "example": (
                f"If today is {start_day}, moving by {delta} days completes {abs(q)} week(s) with remainder {r}. "
                f"Counting {r} day(s) forward from {start_day} lands on {target_day} ({delta} mod 7 = {r})."
            ),
            "why_useful": (
                "A week has 7 days; complete multiples of 7 return to the exact same weekday, so only the remainder matters."
            ),
            "cs_engineering_connection": (
                "Used in calendar algorithms (Zeller's congruence), scheduling engines, and recurring weekly cron jobs."
            ),
        }

    if n in (12, 24):
        unit = "12-hour analog" if n == 12 else "24-hour digital"
        if operation == "add" and b is not None:
            ex = (
                f"Starting at hour {a % n} and advancing {b} hours reaches ({a} + {b}) mod {n} = {r} "
                f"on a {unit} clock (crossing {q} full {n}-hour cycle(s))."
            )
        else:
            ex = (
                f"On a {unit} clock, {a} total hours wrap around {q} complete {n}-hour cycle(s) and stop at hour {r} "
                f"({r:02d}:00)."
            )
        return {
            "title": f"Clock & Cyclic Timekeeping (Modulo {n})",
            "application": f"{unit.capitalize()} time wrap-around and elapsed duration tracking",
            "example": ex,
            "why_useful": (
                f"Time-of-day wraps around every {n} hours; modular arithmetic maps any accumulated duration back to a valid dial position."
            ),
            "cs_engineering_connection": (
                "Used in digital watches, flight/train timetable wrap-around, and Unix timestamp formatting."
            ),
        }

    if n == 60:
        return {
            "title": "Minute / Second Hand Wrap-Around (Modulo 60)",
            "application": "Sexagesimal timekeeping for minutes and seconds",
            "example": (
                f"{a} total seconds (or minutes) equal {q} full minute(s)/hour(s) plus remainder {r} "
                f"({a} = 60 × {q} + {r}), placing the hand at mark {r:02d}."
            ),
            "why_useful": (
                "Each minute has 60 seconds and each hour has 60 minutes; quotient gives carry-over and remainder gives the dial reading."
            ),
            "cs_engineering_connection": (
                "Used in real-time clocks (RTC), media player scrubbers, and degree-minute-second GPS coordinates."
            ),
        }

    if n == 3:
        shifts = ["Morning", "Evening", "Night"]
        return {
            "title": "3-Shift Workforce Rotation (Modulo 3)",
            "application": "Cyclic scheduling of 3-shift industrial or hospital operations",
            "example": (
                f"With 3 repeating shifts ({', '.join(shifts)}), index {r} corresponds to the {shifts[r]} shift "
                f"after {q} complete 3-shift cycle(s)."
            ),
            "why_useful": (
                "Ensures fair, deterministic rotation across fixed shift slots without manually listing every day."
            ),
            "cs_engineering_connection": (
                "Used in hospital rostering, round-robin load balancers, and 3-phase electrical balancing."
            ),
        }

    return {
        "title": f"Circular Buffers, Hash Buckets & Cyclic Indexing (Modulo {n})",
        "application": f"Mapping arbitrary integers into a fixed {n}-slot ring (0 to {n - 1})",
        "example": (
            f"In a circular array or hash table with {n} slots (indexed 0 to {n - 1}), item/step {a if b is None else f'{a} ({operation}) {b}'} "
            f"wraps around {q} complete revolution(s) and lands at slot index {r}."
        ),
        "why_useful": (
            f"Any unbounded integer is mapped deterministically into the finite set {{0, 1, ..., {n - 1}}} without exceeding memory bounds."
        ),
        "cs_engineering_connection": (
            "Core mechanism in ring buffers (audio/network queues), hash tables, round-robin CPU schedulers, and pseudorandom generators."
        ),
    }


def calculate_modular(data: Dict[str, Any]) -> Dict[str, Any]:
    """Compute modular division, addition, subtraction, multiplication, or exponentiation."""
    operation = str(data.get("operation", "mod")).strip().lower()
    if operation not in {"mod", "add", "sub", "mul", "pow"}:
        raise ValidationError("Operation must be one of: mod, add, sub, mul, pow.")

    a = parse_int(data.get("a"), "a")
    n = validate_modulus(parse_int(data.get("n"), "n"), "n")

    b: int | None = None
    steps: List[str] = []

    if operation == "mod":
        q, r = divmod(a, n)
        formula = "a = q × n + r,  with 0 ≤ r < n"
        steps = [
            f"Given dividend a = {a} and modulus n = {n}.",
            f"Compute integer quotient using Euclidean division: q = floor({a} / {n}) = {q}.",
            f"Compute non-negative remainder: r = {a} - ({q} × {n}) = {r}.",
            f"Verify: {q} × {n} + {r} = {q * n + r} and 0 ≤ {r} < {n}.",
        ]
        summary = f"{a} mod {n} = {r} (quotient q = {q})"
        explanation = (
            f"Dividing {a} by {n} yields quotient {q} and exact non-negative remainder {r}. "
            f"Even for negative integers, modular arithmetic keeps 0 ≤ r < {n}."
        )
        sim_data = {
            "mode": "circle_step",
            "modulus": n,
            "start": 0,
            "steps_count": a,
            "quotient": q,
            "remainder": r,
            "label": f"{a} mod {n} = {r}",
        }
    elif operation == "add":
        b = parse_int(data.get("b"), "b")
        raw = a + b
        q, r = divmod(raw, n)
        formula = "(a + b) mod n = ((a mod n) + (b mod n)) mod n"
        steps = [
            f"Reduce operands modulo {n}: {a} mod {n} = {a % n}, {b} mod {n} = {b % n}.",
            f"Add values: {a} + {b} = {raw}.",
            f"Divide sum by {n}: {raw} = {q} × {n} + {r}.",
            f"Result: ({a} + {b}) mod {n} = {r}.",
        ]
        summary = f"({a} + {b}) mod {n} = {r}"
        explanation = f"Modular addition wraps the sum {raw} around the {n}-element ring to residue {r}."
        sim_data = {
            "mode": "circle_op",
            "modulus": n,
            "start": a % n,
            "delta": b,
            "quotient": q,
            "remainder": r,
            "label": summary,
        }
    elif operation == "sub":
        b = parse_int(data.get("b"), "b")
        raw = a - b
        q, r = divmod(raw, n)
        formula = "(a - b) mod n = ((a mod n) - (b mod n)) mod n"
        steps = [
            f"Reduce operands modulo {n}: {a} mod {n} = {a % n}, {b} mod {n} = {b % n}.",
            f"Subtract values: {a} - {b} = {raw}.",
            f"Euclidean division by {n}: {raw} = {q} × {n} + {r} (ensuring 0 ≤ r < {n}).",
            f"Result: ({a} - {b}) mod {n} = {r}.",
        ]
        summary = f"({a} - {b}) mod {n} = {r}"
        explanation = f"Modular subtraction moves backward by {b} from {a} on the {n}-cycle, landing at {r}."
        sim_data = {
            "mode": "circle_op",
            "modulus": n,
            "start": a % n,
            "delta": -b,
            "quotient": q,
            "remainder": r,
            "label": summary,
        }
    elif operation == "mul":
        b = parse_int(data.get("b"), "b")
        raw = a * b
        q, r = divmod(raw, n)
        formula = "(a × b) mod n = ((a mod n) × (b mod n)) mod n"
        steps = [
            f"Reduce factors modulo {n}: {a} mod {n} = {a % n}, {b} mod {n} = {b % n}.",
            f"Multiply: {a} × {b} = {raw} (reduced product: {(a % n) * (b % n)}).",
            f"Divide by {n}: {raw} = {q} × {n} + {r}.",
            f"Result: ({a} × {b}) mod {n} = {r}.",
        ]
        summary = f"({a} × {b}) mod {n} = {r}"
        explanation = f"Modular multiplication scales {a} by {b} and takes the remainder modulo {n}, giving {r}."
        sim_data = {
            "mode": "circle_op",
            "modulus": n,
            "start": 0,
            "delta": raw,
            "quotient": q,
            "remainder": r,
            "label": summary,
        }
    else:  # pow
        b = parse_int(data.get("b"), "exponent")
        if b < 0:
            raise ValidationError("Exponent must be a non-negative integer (e ≥ 0).")
        r, trace = mod_pow_steps(a, b, n)
        q = 0
        formula = "a^e mod n  (Binary Square-and-Multiply)"
        steps = [
            f"Compute {a}^{b} mod {n}.",
            f"Base reduction: {a} mod {n} = {a % n}.",
            f"Binary representation of exponent {b}: {bin(b)[2:]}.",
        ]
        for item in trace[:16]:
            steps.append(f"  Bit {item.get('bit', '-')}: {item['action']}")
        if len(trace) > 16:
            steps.append(f"  ... ({len(trace) - 16} additional bit steps)")
        steps.append(f"Final result using exact Python pow({a}, {b}, {n}) = {r}.")
        summary = f"{a}^{b} mod {n} = {r}"
        explanation = (
            f"Using binary exponentiation, {a}^{b} mod {n} evaluates to {r} in O(log e) modular multiplications "
            f"without materializing the full unreduced power."
        )
        sim_data = {
            "mode": "mod_pow",
            "base": a,
            "exponent": b,
            "modulus": n,
            "remainder": r,
            "trace": trace[:32],
            "label": summary,
        }

    real_life = _dynamic_real_life_modular(operation, a, b, n, q, r)

    return build_response(
        topic="Modular Arithmetic",
        inputs={"operation": operation, "a": a, "b": b, "n": n},
        result={
            "primary": str(r),
            "summary": summary,
            "quotient": q if operation != "pow" else None,
            "remainder": r,
            "modulus": n,
        },
        formula=formula,
        steps=steps,
        explanation=explanation,
        real_life=real_life,
        simulation=sim_data,
        related_concepts=[
            "Congruence Relation (a ≡ b mod n)",
            "Euclidean Division Algorithm",
            "Residue Classes Modulo n",
            "Modular Exponentiation in RSA",
        ],
    )
