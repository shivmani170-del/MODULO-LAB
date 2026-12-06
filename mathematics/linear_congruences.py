"""Module 3: Linear Congruences ax ≡ b (mod n)."""

from __future__ import annotations

from typing import Any, Dict, List

from .common import build_response, extended_gcd, parse_int, validate_modulus


def solve_linear_congruence(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Solve ax ≡ b (mod n).
    Finds gcd(a, n), checks solvability (g | b), and enumerates all g distinct solutions mod n.
    """
    a = parse_int(data.get("a"), "a")
    b = parse_int(data.get("b"), "b")
    n = validate_modulus(parse_int(data.get("n"), "n"), "n")

    a_mod = a % n
    b_mod = b % n
    g, x0_raw, _, trace = extended_gcd(a, n)

    steps: List[str] = [
        f"Solve {a}x ≡ {b} (mod {n}).",
        f"Reduce coefficients modulo {n}: {a_mod}x ≡ {b_mod} (mod {n}).",
        f"Compute g = gcd({a}, {n}) = {g}.",
    ]

    if b % g != 0:
        steps.append(f"Check solvability: {g} does NOT divide {b} ({b} mod {g} = {b % g} ≠ 0).")
        steps.append("Therefore, NO integer solution exists.")
        return build_response(
            topic="Linear Congruence Solver",
            inputs={"a": a, "b": b, "n": n},
            result={
                "primary": "No Solution",
                "summary": f"{a}x ≡ {b} (mod {n}) has no solution",
                "has_solution": False,
                "gcd": g,
                "solution_count": 0,
                "solutions": [],
            },
            formula="ax ≡ b (mod n) has solutions ⟺ gcd(a, n) | b",
            steps=steps,
            explanation=(
                f"Because gcd({a}, {n}) = {g} does not divide {b}, any integer multiple {a}x - {n}y is a multiple of {g} "
                f"and can never equal {b}."
            ),
            real_life={
                "title": "Impossible Cyclic Alignment & Stride Collision Avoidance",
                "application": "Detecting unreachable states in fixed-stride scheduling or ring buffers",
                "example": (
                    f"Advancing by steps of {a} around a {n}-slot ring can only visit slots that are multiples of "
                    f"gcd({a}, {n}) = {g}. Slot {b_mod} is unreachable because {g} ∤ {b}."
                ),
                "why_useful": (
                    "Before launching a cyclic schedule or cryptographic key step, checking gcd(a, n) | b proves "
                    "whether a target state can ever be reached."
                ),
                "cs_engineering_connection": (
                    "Used in hash-table probing (avoiding dead slots), affine cipher key validation, and gear-ratio synchronization."
                ),
            },
            simulation={
                "mode": "linear_congruence",
                "a": a,
                "b": b,
                "n": n,
                "gcd": g,
                "solutions": [],
                "has_solution": False,
            },
            related_concepts=[
                "Extended Euclidean Algorithm",
                "Modular Multiplicative Inverse",
                "Linear Diophantine Equations",
            ],
        )

    # Solvable: divide through by g
    a1 = a // g
    b1 = b // g
    n1 = n // g
    # x0_raw satisfies a * x0_raw + n * y0 = g => a1 * x0_raw ≡ 1 (mod n1)
    base_sol = (x0_raw * b1) % n1
    solutions = sorted([(base_sol + k * n1) % n for k in range(g)])
    # Deduplicate while preserving sorted order (already distinct mod n)
    display_limit = 50
    shown_solutions = solutions[:display_limit]

    for row in trace[:8]:
        steps.append(
            f"  EEA: {row['dividend']} = {row['quotient']} × {row['divisor']} + {row['remainder']}"
        )
    steps.append(f"Since {g} divides {b}, exactly {g} incongruent solution(s) exist modulo {n}.")
    if g > 1:
        steps.append(f"Divide equation by g = {g}: {a1}x ≡ {b1} (mod {n1}).")
    steps.append(
        f"Inverse of {a1} mod {n1} from Extended GCD gives particular solution x₀ ≡ {base_sol} (mod {n1})."
    )
    if g == 1:
        steps.append(f"Unique solution modulo {n}: x ≡ {solutions[0]} (mod {n}).")
        summary = f"x ≡ {solutions[0]} (mod {n}) (unique solution)"
    else:
        sol_str = ", ".join(str(s) for s in shown_solutions)
        if len(solutions) > display_limit:
            sol_str += f", ... ({len(solutions)} total)"
        steps.append(f"All {g} solutions modulo {n} (x₀ + k·{n1}): x ≡ {{{sol_str}}} (mod {n}).")
        summary = f"x ≡ {{{sol_str}}} (mod {n}) ({g} solutions)"

    first_sol = solutions[0]
    real_life = {
        "title": "Affine Cipher Decryption & Cyclic Stride Synchronization",
        "application": "Inverting modular linear transformations and predicting cyclic alignment steps",
        "example": (
            f"If a machine advances {a} positions per cycle on a {n}-position dial and needs to reach position {b_mod}, "
            f"solving {a}x ≡ {b} (mod {n}) shows it hits that position at step x = {first_sol}"
            + (f" (and every {n1} steps thereafter: {', '.join(str(s) for s in solutions[:5])})." if g > 1 else f" (uniquely every {n} steps).")
        ),
        "why_useful": (
            "Linear congruences invert modular scaling (ax mod n) without floating-point division, recovering exact integer steps or keys."
        ),
        "cs_engineering_connection": (
            "Used in affine cipher decryption, LCG pseudorandom stream reversal, and RSA private-key computation (e·d ≡ 1 mod φ(n))."
        ),
    }

    return build_response(
        topic="Linear Congruence Solver",
        inputs={"a": a, "b": b, "n": n},
        result={
            "primary": str(solutions[0]) if g == 1 else f"{g} solutions",
            "summary": summary,
            "has_solution": True,
            "gcd": g,
            "reduced_modulus": n1,
            "solution_count": g,
            "solutions": solutions[:200],
            "truncated": len(solutions) > 200,
        },
        formula="ax ≡ b (mod n)  ⟹  x ≡ x₀ + k(n / gcd(a, n)) (mod n),  k = 0..gcd(a, n)-1",
        steps=steps,
        explanation=(
            f"Since gcd({a}, {n}) = {g} divides {b}, the congruence has {g} distinct solution(s) modulo {n}, "
            f"verified by substituting x = {first_sol}: ({a} × {first_sol}) mod {n} = {(a * first_sol) % n} = {b_mod}."
        ),
        real_life=real_life,
        simulation={
            "mode": "linear_congruence",
            "a": a,
            "b": b,
            "n": n,
            "gcd": g,
            "solutions": solutions[:32],
            "has_solution": True,
        },
        related_concepts=[
            "Extended Euclidean Algorithm",
            "Chinese Remainder Theorem",
            "Modular Multiplicative Inverse",
            "RSA Key Equation e·d ≡ 1 (mod φ(n))",
        ],
    )
