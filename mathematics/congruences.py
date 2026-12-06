"""Module 2: Introduction to Congruences (a ≡ b (mod n))."""

from __future__ import annotations

from typing import Any, Dict

from .common import build_response, parse_int, validate_modulus


def check_congruence(data: Dict[str, Any]) -> Dict[str, Any]:
    """Check whether a ≡ b (mod n) and explain residue equivalence."""
    a = parse_int(data.get("a"), "a")
    b = parse_int(data.get("b"), "b")
    n = validate_modulus(parse_int(data.get("n"), "n"), "n")

    qa, ra = divmod(a, n)
    qb, rb = divmod(b, n)
    diff = a - b
    k, diff_rem = divmod(diff, n)
    is_congruent = diff_rem == 0

    status_symbol = "≡" if is_congruent else "≢"
    summary = f"{a} {status_symbol} {b} (mod {n})"

    steps = [
        f"Compute remainder of a: {a} = ({qa}) × {n} + {ra}, so {a} mod {n} = {ra}.",
        f"Compute remainder of b: {b} = ({qb}) × {n} + {rb}, so {b} mod {n} = {rb}.",
        f"Compute difference: a - b = {a} - ({b}) = {diff}.",
        (
            f"Check divisibility by {n}: {diff} = ({k}) × {n} + 0 → {n} divides ({a} - {b})."
            if is_congruent
            else f"Check divisibility by {n}: {diff} = ({k}) × {n} + {diff_rem} → {n} does NOT divide ({a} - {b})."
        ),
        f"Conclusion: {summary} ({'Congruent' if is_congruent else 'Not Congruent'}).",
    ]

    if is_congruent:
        explanation = (
            f"{a} and {b} belong to the exact same residue class [{ra}]_{n} because both leave remainder {ra} "
            f"when divided by {n} (equivalently, their difference {diff} is an exact multiple {k} × {n})."
        )
        real_life = {
            "title": f"Equivalence Classes & Cyclic Synchronization (Modulo {n})",
            "application": "Check digits, synchronized periodic events, and hash bucket collisions",
            "example": (
                f"On a {n}-state cycle (such as a {n}-hour dial or {n}-bucket hash table), positions {a} and {b} "
                f"land on the exact same slot {ra} because they differ by {k} complete cycle(s) of {n}."
            ),
            "why_useful": (
                "Congruence lets engineers treat infinitely many integers that share a remainder as equivalent "
                "for cyclic validation, error detection, and modular arithmetic."
            ),
            "cs_engineering_connection": (
                "Used in ISBN/credit-card check digits (Luhn/mod-11), hash-table collision detection, and cyclic redundancy checks."
            ),
        }
    else:
        explanation = (
            f"{a} leaves remainder {ra} while {b} leaves remainder {rb} modulo {n}. "
            f"Since {ra} ≠ {rb}, they belong to different residue classes."
        )
        real_life = {
            "title": f"Error & Mismatch Detection via Congruence (Modulo {n})",
            "application": "Detecting corrupted IDs, mismatched schedules, or distinct hash buckets",
            "example": (
                f"In a {n}-slot system, {a} maps to slot {ra} whereas {b} maps to slot {rb}. "
                f"Because {ra} ≠ {rb}, a congruence check immediately flags a mismatch (off by {diff_rem} modulo {n})."
            ),
            "why_useful": (
                "Non-congruence guarantees two values cannot represent the same cyclic phase or valid check-digit state."
            ),
            "cs_engineering_connection": (
                "Used in barcode/ISBN error detection, packet checksum verification, and calendar phase mismatch alerts."
            ),
        }

    return build_response(
        topic="Congruence Relation",
        inputs={"a": a, "b": b, "n": n},
        result={
            "primary": "Congruent" if is_congruent else "Not Congruent",
            "summary": summary,
            "is_congruent": is_congruent,
            "remainder_a": ra,
            "remainder_b": rb,
            "difference": diff,
            "multiple_k": k if is_congruent else None,
        },
        formula="a ≡ b (mod n)  ⟺  n | (a - b)  ⟺  a mod n = b mod n",
        steps=steps,
        explanation=explanation,
        real_life=real_life,
        simulation={
            "mode": "congruence_compare",
            "modulus": n,
            "a": a,
            "b": b,
            "rem_a": ra,
            "rem_b": rb,
            "is_congruent": is_congruent,
        },
        related_concepts=[
            "Modular Arithmetic",
            "Equivalence Relations & Partitions",
            "Linear Congruences ax ≡ b (mod n)",
            "ISBN Check Digits",
        ],
    )
