"""Shared exact-integer arithmetic, validation, and response helpers."""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple
from sympy import factorint, isprime


class ValidationError(ValueError):
    """Raised when user inputs violate mathematical or domain constraints."""


def parse_int(value: Any, name: str) -> int:
    """Parse an exact integer from request input without float precision loss."""
    if value is None or (isinstance(value, str) and value.strip() == ""):
        raise ValidationError(f"Missing required integer input: '{name}'.")
    if isinstance(value, bool):
        raise ValidationError(f"Invalid integer for '{name}': boolean values are not allowed.")
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        text = value.strip()
        try:
            return int(text, 10)
        except ValueError as exc:
            raise ValidationError(f"'{name}' must be a valid integer (got '{value}').") from exc
    if isinstance(value, float):
        if value.is_integer():
            return int(value)
        raise ValidationError(f"'{name}' must be an integer, not a decimal ({value}).")
    raise ValidationError(f"Invalid type for '{name}'.")


def validate_modulus(n: int, name: str = "n", min_value: int = 1) -> int:
    """Ensure modulus is strictly positive (or >= min_value)."""
    if n < min_value:
        if n == 0:
            raise ValidationError(f"Modulus '{name}' cannot be zero (division by zero is undefined).")
        raise ValidationError(f"Modulus '{name}' must be at least {min_value} (got {n}).")
    return n


def extended_gcd(a: int, b: int) -> Tuple[int, int, int, List[Dict[str, int]]]:
    """
    Compute (g, x, y, trace) such that a*x + b*y = g = gcd(|a|, |b|).
    Uses exact Python integer arithmetic and records each Euclidean division step.
    """
    orig_a, orig_b = a, b
    r0, r1 = abs(a), abs(b)
    s0, s1 = 1, 0
    t0, t1 = 0, 1
    trace: List[Dict[str, int]] = []

    while r1 != 0:
        q = r0 // r1
        r2 = r0 - q * r1
        s2 = s0 - q * s1
        t2 = t0 - q * t1
        trace.append({
            "dividend": r0,
            "divisor": r1,
            "quotient": q,
            "remainder": r2,
            "s": s2,
            "t": t2,
        })
        r0, r1 = r1, r2
        s0, s1 = s1, s2
        t0, t1 = t1, t2

    x = s0 if orig_a >= 0 else -s0
    y = t0 if orig_b >= 0 else -t0
    return r0, x, y, trace


def mod_inverse(a: int, m: int) -> Optional[int]:
    """Return modular inverse of a modulo m, or None if gcd(a, m) != 1."""
    validate_modulus(m, "m")
    g, x, _, _ = extended_gcd(a, m)
    if g != 1:
        return None
    return x % m


def check_prime(n: int) -> bool:
    """Exact primality check powered by SymPy."""
    return bool(isprime(n))


def factorize_integer(n: int) -> Dict[int, int]:
    """Return prime factorization {prime: exponent} for n >= 2."""
    if n < 2:
        return {}
    return {int(p): int(e) for p, e in factorint(n).items()}


def mod_pow_steps(base: int, exponent: int, modulus: int) -> Tuple[int, List[Dict[str, Any]]]:
    """
    Compute (base ** exponent) % modulus using binary square-and-multiply,
    recording every step while matching Python's exact pow(base, exponent, modulus).
    """
    validate_modulus(modulus, "modulus")
    if exponent < 0:
        raise ValidationError("Exponent must be non-negative for modular exponentiation.")

    exact_result = pow(base, exponent, modulus)
    steps: List[Dict[str, Any]] = []

    if modulus == 1:
        steps.append({
            "bit_index": 0,
            "bit": 0,
            "action": "Any integer mod 1 is 0",
            "result": 0,
            "base": 0,
        })
        return 0, steps

    if exponent == 0:
        steps.append({
            "bit_index": 0,
            "bit": 0,
            "action": f"{base}^0 mod {modulus} = 1",
            "result": 1,
            "base": base % modulus,
        })
        return exact_result, steps

    bits = bin(exponent)[2:]
    # Left-to-right binary exponentiation trace (capped for huge exponents)
    if len(bits) <= 64:
        acc = 1
        b_mod = base % modulus
        for idx, bit_char in enumerate(bits):
            bit = int(bit_char)
            squared = (acc * acc) % modulus
            if bit == 1:
                next_acc = (squared * b_mod) % modulus
                action = f"Square ({acc}^2 ≡ {squared}) and multiply by {b_mod} -> {next_acc}"
            else:
                next_acc = squared
                action = f"Square ({acc}^2 ≡ {squared}) -> {next_acc}"
            steps.append({
                "step": idx + 1,
                "bit": bit,
                "prev": acc,
                "squared": squared,
                "result": next_acc,
                "action": action,
            })
            acc = next_acc
    else:
        steps.append({
            "step": 1,
            "bit": None,
            "result": exact_result,
            "action": f"Binary exponentiation completed in {len(bits)} bit steps using pow({base}, {exponent}, {modulus}) = {exact_result}",
        })

    return exact_result, steps


def build_response(
    *,
    topic: str,
    inputs: Dict[str, Any],
    result: Dict[str, Any],
    formula: str,
    steps: List[str],
    explanation: str,
    real_life: Dict[str, str],
    simulation: Dict[str, Any],
    related_concepts: List[str],
) -> Dict[str, Any]:
    """Construct the universal structured calculation payload expected by the UI."""
    return {
        "ok": True,
        "topic": topic,
        "inputs": inputs,
        "result": result,
        "formula": formula,
        "steps": steps,
        "explanation": explanation,
        "real_life": real_life,
        "simulation": simulation,
        "related_concepts": related_concepts,
    }
