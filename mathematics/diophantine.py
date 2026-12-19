"""Module 6: Linear Diophantine Equations (ax + by = c)."""

from __future__ import annotations

import math
from typing import Any, Dict, List

from .common import ValidationError, build_response, extended_gcd, parse_int


def solve_diophantine(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Solve ax + by = c over the integers using the Extended Euclidean Algorithm.
    Supports user-selected parameter range [t_min, t_max] for listing solutions.
    """
    a = parse_int(data.get("a"), "a")
    b = parse_int(data.get("b"), "b")
    c = parse_int(data.get("c"), "c")
    t_min = parse_int(data.get("t_min", -3), "t_min")
    t_max = parse_int(data.get("t_max", 3), "t_max")

    if t_min > t_max:
        raise ValidationError("Parameter range must satisfy t_min ≤ t_max.")
    if t_max - t_min > 50:
        raise ValidationError("Please keep the parameter range (t_max - t_min) ≤ 50.")

    if a == 0 and b == 0:
        if c == 0:
            return build_response(
                topic="Linear Diophantine Equation",
                inputs={"a": a, "b": b, "c": c, "t_min": t_min, "t_max": t_max},
                result={
                    "primary": "Infinitely many solutions",
                    "summary": "0x + 0y = 0 holds for all integers (x, y) ∈ ℤ²",
                    "has_solution": True,
                    "gcd": 0,
                    "solutions": [{"t": t, "x": t, "y": 0} for t in range(t_min, t_max + 1)],
                },
                formula="0·x + 0·y = 0",
                steps=["Both coefficients a = 0 and b = 0, and c = 0.", "Every integer pair (x, y) satisfies 0 = 0."],
                explanation="Degenerate identity 0 = 0 holds for all integer pairs.",
                real_life={
                    "title": "Trivial Balance Constraint",
                    "application": "Zero-cost constraint verification",
                    "example": "When two resource weights are zero and target is zero, any integer allocation satisfies the equation.",
                    "why_useful": "Edge-case validation prevents division by zero in automated solvers.",
                    "cs_engineering_connection": "Boundary handling in integer linear programming (ILP) pre-solvers.",
                },
                simulation={"mode": "diophantine_plot", "a": 0, "b": 0, "c": 0, "points": []},
                related_concepts=["Extended Euclidean Algorithm", "Linear Congruences"],
            )
        raise ValidationError("No solution exists for 0x + 0y = c when c ≠ 0.")

    g, xg, yg, trace = extended_gcd(a, b)
    steps: List[str] = [
        f"Solve {a}x + {b}y = {c} for integers x, y ∈ ℤ.",
        f"Compute gcd({a}, {b}) = {g}.",
    ]
    for row in trace[:8]:
        steps.append(f"  EEA: {row['dividend']} = {row['quotient']} × {row['divisor']} + {row['remainder']}")

    if c % g != 0:
        steps.append(f"Solvability test: {g} does NOT divide {c} ({c} mod {g} = {c % g} ≠ 0).")
        steps.append("Therefore, NO integer solution (x, y) exists.")
        return build_response(
            topic="Linear Diophantine Equation",
            inputs={"a": a, "b": b, "c": c, "t_min": t_min, "t_max": t_max},
            result={
                "primary": "No Integer Solution",
                "summary": f"{a}x + {b}y = {c} has no integer solutions",
                "has_solution": False,
                "gcd": g,
                "solutions": [],
            },
            formula="ax + by = c has integer solutions ⟺ gcd(a, b) | c",
            steps=steps,
            explanation=(
                f"Every integer combination {a}x + {b}y is divisible by gcd({a}, {b}) = {g}. "
                f"Since {g} does not divide {c}, no integer lattice point lies on the line {a}x + {b}y = {c}."
            ),
            real_life={
                "title": "Infeasible Discrete Packaging / Resource Allocation",
                "application": "Proving exact batch targets cannot be formed from fixed container sizes",
                "example": (
                    f"Using containers of sizes {abs(a)} and {abs(b)}, every combined total must be a multiple of "
                    f"gcd({a}, {b}) = {g}. A target of {c} is mathematically impossible without splitting a unit."
                ),
                "why_useful": (
                    "Avoids wasted brute-force search in logistics, coin-change systems, and discrete scheduling."
                ),
                "cs_engineering_connection": "Used in integer linear programming feasibility checks and compiler loop-dependence analysis.",
            },
            simulation={"mode": "diophantine_plot", "a": a, "b": b, "c": c, "points": [], "has_solution": False},
            related_concepts=["Extended Euclidean Algorithm", "Linear Congruences", "Integer Lattice Geometry"],
        )

    scale = c // g
    x0 = xg * scale
    y0 = yg * scale
    step_x = b // g
    step_y = -(a // g)

    # Shift (x0, y0) close to origin so t=0 is centered around small values
    if step_x != 0:
        shift = round(-x0 / step_x)
        x0 += shift * step_x
        y0 += shift * step_y
    elif step_y != 0:
        shift = round(-y0 / step_y)
        x0 += shift * step_x
        y0 += shift * step_y

    solutions = [
        {"t": t, "x": x0 + step_x * t, "y": y0 + step_y * t}
        for t in range(t_min, t_max + 1)
    ]

    non_negative = [s for s in solutions if s["x"] >= 0 and s["y"] >= 0]

    steps.extend([
        f"Since {g} divides {c} ({c} = {g} × {scale}), infinitely many integer solutions exist.",
        f"From Extended GCD: ({a})({xg}) + ({b})({yg}) = {g}.",
        f"Multiply by {scale} (and center near origin): particular solution (x₀, y₀) = ({x0}, {y0}).",
        f"Verify particular solution: {a}({x0}) + {b}({y0}) = {a * x0 + b * y0} = {c}.",
        f"General solution for any integer t ∈ ℤ: x = {x0} + ({step_x})t,  y = {y0} + ({step_y})t.",
    ])

    general_formula = f"x = {x0} + ({step_x})t,  y = {y0} + ({step_y})t  (t ∈ ℤ)"

    if non_negative:
        ex_pt = non_negative[0]
        rl_example = (
            f"Suppose item A takes {a} units and item B takes {b} units toward an exact total of {c}. "
            f"One non-negative integer allocation from the general solution is x = {ex_pt['x']} of A and "
            f"y = {ex_pt['y']} of B ({a}×{ex_pt['x']} + {b}×{ex_pt['y']} = {c})."
        )
    else:
        ex_pt = solutions[len(solutions) // 2]
        rl_example = (
            f"Balancing offsets of {a} and {b} to reach net value {c} yields integer pairs such as "
            f"(x, y) = ({ex_pt['x']}, {ex_pt['y']}), verified by {a}({ex_pt['x']}) + {b}({ex_pt['y']}) = {c}."
        )

    real_life = {
        "title": "Exact Resource Allocation, Packaging & Discrete Scheduling",
        "application": "Finding exact integer combinations of two discrete units, rates, or batch sizes",
        "example": rl_example,
        "why_useful": (
            "Real-world items (packets, trucks, crew shifts, currency denominations) cannot be split into fractions; "
            "Diophantine equations find every exact integer combination."
        ),
        "cs_engineering_connection": (
            "Used in compiler data-dependence testing (array index collisions), network packet sizing, and cryptographic key generation."
        ),
    }

    return build_response(
        topic="Linear Diophantine Equation",
        inputs={"a": a, "b": b, "c": c, "t_min": t_min, "t_max": t_max},
        result={
            "primary": f"({x0}, {y0})",
            "summary": general_formula,
            "has_solution": True,
            "gcd": g,
            "particular": {"x0": x0, "y0": y0},
            "step": {"dx": step_x, "dy": step_y},
            "solutions": solutions,
            "non_negative_count": len(non_negative),
        },
        formula=f"x = x₀ + (b/g)t,  y = y₀ - (a/g)t,  where g = gcd(a, b) = {g}",
        steps=steps,
        explanation=(
            f"Since gcd({a}, {b}) = {g} divides {c}, integer points on the line {a}x + {b}y = {c} occur regularly "
            f"with step vector ({step_x}, {step_y})."
        ),
        real_life=real_life,
        simulation={
            "mode": "diophantine_plot",
            "a": a,
            "b": b,
            "c": c,
            "points": solutions,
            "particular": {"x": x0, "y": y0},
            "has_solution": True,
        },
        related_concepts=[
            "Extended Euclidean Algorithm",
            "Linear Congruences ax ≡ c (mod b)",
            "Chinese Remainder Theorem",
        ],
    )
