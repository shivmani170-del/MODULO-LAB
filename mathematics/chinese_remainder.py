"""Module 7: System of Linear Congruences (Chinese Remainder Theorem, general & coprime)."""

from __future__ import annotations

import math
from typing import Any, Dict, List, Tuple

from .common import ValidationError, build_response, extended_gcd, parse_int, validate_modulus


def _parse_congruences(raw: Any) -> List[Tuple[int, int]]:
    if not isinstance(raw, list) or len(raw) < 2:
        raise ValidationError("Please provide at least two congruences [{r, m}, ...].")
    if len(raw) > 8:
        raise ValidationError("Please provide at most 8 congruences at a time.")

    parsed: List[Tuple[int, int]] = []
    for idx, item in enumerate(raw):
        if not isinstance(item, dict):
            raise ValidationError(f"Congruence #{idx + 1} must be an object with 'r' and 'm'.")
        r = parse_int(item.get("r"), f"r[{idx + 1}]")
        m = validate_modulus(parse_int(item.get("m"), f"m[{idx + 1}]"), f"m[{idx + 1}]")
        parsed.append((r % m, m))
    return parsed


def solve_chinese_remainder(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Solve a system of linear congruences x ≡ r_i (mod m_i).
    Handles both pairwise coprime systems (classic CRT formula) and
    compatible systems with non-coprime moduli (generalized CRT).
    """
    congruences = _parse_congruences(data.get("congruences"))

    # Check whether all moduli are pairwise coprime
    moduli = [m for _, m in congruences]
    all_coprime = True
    for i in range(len(moduli)):
        for j in range(i + 1, len(moduli)):
            if math.gcd(moduli[i], moduli[j]) != 1:
                all_coprime = False
                break
        if not all_coprime:
            break

    steps: List[str] = ["Input system of congruences:"]
    for idx, (r, m) in enumerate(congruences, start=1):
        steps.append(f"  ({idx}) x ≡ {r} (mod {m})")

    if all_coprime:
        M = 1
        for m in moduli:
            M *= m
        steps.append(f"All moduli are pairwise coprime. Combined modulus M = {' × '.join(str(m) for m in moduli)} = {M}.")
        total = 0
        for idx, (r, m) in enumerate(congruences, start=1):
            Mi = M // m
            g, yi_raw, _, _ = extended_gcd(Mi, m)
            assert g == 1
            yi = yi_raw % m
            term = (r * Mi * yi) % M
            total = (total + term) % M
            steps.append(
                f"  For congruence ({idx}): M_{idx} = {M}/{m} = {Mi}; inverse y_{idx} = {Mi}⁻¹ mod {m} = {yi}; "
                f"contribution = {r} × {Mi} × {yi} ≡ {term} (mod {M})."
            )
        x_sol = total % M
        combined_mod = M
        method_note = "Classical CRT (pairwise coprime moduli)"
    else:
        steps.append("Moduli are NOT all pairwise coprime; applying generalized pairwise CRT merging:")
        cur_r, cur_m = congruences[0]
        for idx in range(1, len(congruences)):
            next_r, next_m = congruences[idx]
            g, s, _, _ = extended_gcd(cur_m, next_m)
            diff = next_r - cur_r
            if diff % g != 0:
                steps.append(
                    f"  Merging x ≡ {cur_r} (mod {cur_m}) with x ≡ {next_r} (mod {next_m}): "
                    f"gcd({cur_m}, {next_m}) = {g}, but ({next_r} - {cur_r}) = {diff} is NOT divisible by {g}."
                )
                steps.append("System is INCOMPATIBLE — no solution exists.")
                return build_response(
                    topic="Chinese Remainder Theorem",
                    inputs={"congruences": [{"r": r, "m": m} for r, m in congruences]},
                    result={
                        "primary": "No Solution (Incompatible)",
                        "summary": "Incompatible system of congruences",
                        "has_solution": False,
                        "solution": None,
                        "modulus": None,
                    },
                    formula="Pairwise compatibility: (rᵢ - rⱼ) ≡ 0 (mod gcd(mᵢ, mⱼ))",
                    steps=steps,
                    explanation=(
                        f"Congruence x ≡ {cur_r} (mod {cur_m}) and x ≡ {next_r} (mod {next_m}) conflict modulo {g} "
                        f"because {cur_r % g} ≠ {next_r % g}."
                    ),
                    real_life={
                        "title": "Non-Intersecting Periodic Schedules",
                        "application": "Detecting periodic systems that never synchronize",
                        "example": (
                            f"Two cycles with periods {cur_m} and {next_m} and offsets {cur_r} and {next_r} "
                            f"never coincide because they stay permanently out of phase modulo gcd({cur_m}, {next_m}) = {g}."
                        ),
                        "why_useful": (
                            "Prevents infinite waits in real-time scheduling, traffic-signal phasing, and distributed task coordination."
                        ),
                        "cs_engineering_connection": "Used in real-time bus arbitration and deadlock/starvation verification.",
                    },
                    simulation={
                        "mode": "crt_cycles",
                        "congruences": [{"r": r, "m": m} for r, m in congruences],
                        "has_solution": False,
                    },
                    related_concepts=["Linear Congruences", "Least Common Multiple (LCM)", "Extended Euclidean Algorithm"],
                )
            lcm = (cur_m // g) * next_m
            k = ((diff // g) * s) % (next_m // g)
            new_r = (cur_r + cur_m * k) % lcm
            steps.append(
                f"  Merge ({idx + 1}): gcd({cur_m}, {next_m}) = {g} divides {diff}; "
                f"combined x ≡ {new_r} (mod {lcm})."
            )
            cur_r, cur_m = new_r, lcm
        x_sol = cur_r
        combined_mod = cur_m
        method_note = "Generalized CRT (compatible non-coprime moduli)"

    # Verify solution against every congruence
    verifications = []
    for idx, (r, m) in enumerate(congruences, start=1):
        actual = x_sol % m
        assert actual == r
        verifications.append(f"{x_sol} mod {m} = {actual}")
    steps.append(f"Final solution ({method_note}): x ≡ {x_sol} (mod {combined_mod}).")
    steps.append("Verification: " + ", ".join(verifications) + ".")

    periods_desc = ", ".join(f"{m} (offset {r})" for r, m in congruences)
    real_life = {
        "title": "Synchronizing Periodic Schedules & Multi-Clock Systems",
        "application": "Finding the exact instant when repeating cycles of different lengths coincide",
        "example": (
            f"Consider repeating maintenance or signal cycles with periods and remainders {periods_desc}. "
            f"All cycles align simultaneously at step x = {x_sol}, and repeat together every {combined_mod} units thereafter."
        ),
        "why_useful": (
            "Instead of simulating every step, CRT computes the exact synchronization point x in milliseconds, even for huge combined periods."
        ),
        "cs_engineering_connection": (
            "Used to speed up RSA decryption by ~4× (CRT-RSA mod p and mod q), radar range ambiguity resolution, and distributed time-slot allocation."
        ),
    }

    return build_response(
        topic="Chinese Remainder Theorem",
        inputs={"congruences": [{"r": r, "m": m} for r, m in congruences]},
        result={
            "primary": str(x_sol),
            "summary": f"x ≡ {x_sol} (mod {combined_mod})",
            "has_solution": True,
            "solution": x_sol,
            "modulus": combined_mod,
            "all_coprime": all_coprime,
            "verifications": verifications,
        },
        formula="x ≡ Σ rᵢ·Mᵢ·(Mᵢ⁻¹ mod mᵢ)  (mod Π mᵢ)" if all_coprime else "Iterative merging mod lcm(m₁, m₂, ...)",
        steps=steps,
        explanation=(
            f"The smallest non-negative integer satisfying all {len(congruences)} congruences is x = {x_sol}, "
            f"and solutions repeat every {combined_mod} units."
        ),
        real_life=real_life,
        simulation={
            "mode": "crt_cycles",
            "congruences": [{"r": r, "m": m} for r, m in congruences],
            "solution": x_sol,
            "combined_modulus": combined_mod,
            "has_solution": True,
        },
        related_concepts=[
            "Linear Congruences",
            "RSA Optimization via CRT",
            "Extended Euclidean Algorithm",
        ],
    )
