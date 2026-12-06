"""Modules 4 & 5: The Remainder Theorem & Solving Polynomials (powered by SymPy)."""

from __future__ import annotations

from typing import Any, Dict, List

import sympy as sp

from .common import ValidationError, build_response, parse_int, validate_modulus


def _parse_coefficients(raw: Any) -> List[int]:
    """
    Parse polynomial coefficients from a list or comma/space-separated string.
    Ordered from highest degree to constant term: [c_k, ..., c_1, c_0].
    """
    if isinstance(raw, str):
        tokens = [t.strip() for t in raw.replace(",", " ").split() if t.strip()]
    elif isinstance(raw, list):
        tokens = raw
    else:
        raise ValidationError("Polynomial coefficients must be a list or comma-separated integers (highest degree first).")

    if not tokens:
        raise ValidationError("Please enter at least one polynomial coefficient.")

    coeffs = [parse_int(tok, f"coeff[{idx}]") for idx, tok in enumerate(tokens)]
    # Strip leading zeros unless all zeros
    while len(coeffs) > 1 and coeffs[0] == 0:
        coeffs.pop(0)
    return coeffs


def _format_poly(coeffs: List[int]) -> str:
    x = sp.Symbol("x")
    poly = sp.Poly(coeffs, x)
    return str(poly.as_expr()).replace("**", "^").replace("*", "·")


def solve_polynomial(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Supports:
    - mode='remainder': Remainder Theorem P(x) divided by (x - a), returning P(a) and synthetic division.
    - mode='solve': Full polynomial evaluation, factorization, ordinary roots, AND modular roots P(x) ≡ 0 (mod n).
    """
    mode = str(data.get("mode", "remainder")).strip().lower()
    if mode not in {"remainder", "solve"}:
        raise ValidationError("Polynomial mode must be 'remainder' or 'solve'.")

    coeffs = _parse_coefficients(data.get("coefficients"))
    x = sp.Symbol("x")
    poly_expr = sp.Poly(coeffs, x).as_expr()
    poly_obj = sp.Poly(coeffs, x, domain=sp.QQ)
    degree = int(poly_obj.degree())
    poly_str = _format_poly(coeffs)

    if mode == "remainder":
        a = parse_int(data.get("a"), "a")
        # Horner's method / synthetic division trace
        horner_steps: List[str] = []
        acc = coeffs[0]
        quotient_coeffs: List[int] = [acc]
        horner_steps.append(f"Bring down leading coefficient: {acc}")
        for idx in range(1, len(coeffs)):
            prev = acc
            acc = acc * a + coeffs[idx]
            if idx < len(coeffs) - 1:
                quotient_coeffs.append(acc)
            horner_steps.append(f"Step {idx}: ({prev} × {a}) + ({coeffs[idx]}) = {acc}")

        remainder_sympy = int(sp.rem(poly_expr, x - a, x))
        q_expr, r_expr = sp.div(poly_expr, x - a, x)
        eval_terms = []
        for idx, c in enumerate(coeffs):
            power = len(coeffs) - 1 - idx
            eval_terms.append(f"({c})·({a})^{power}")

        steps = [
            f"Polynomial P(x) = {poly_str} (degree {degree}).",
            f"Divisor is (x - ({a})), so by the Remainder Theorem the remainder is P({a}).",
            f"Direct substitution: P({a}) = {' + '.join(eval_terms)} = {remainder_sympy}.",
            "Synthetic division (Horner's method) trace:",
            *horner_steps,
            f"Quotient Q(x) = {str(q_expr).replace('**', '^')}, Remainder R = {int(r_expr)}.",
        ]

        is_factor = remainder_sympy == 0
        summary = f"P({a}) = {remainder_sympy}" + (" → (x - a) is a factor!" if is_factor else "")
        real_life = {
            "title": "Polynomial Evaluation (Horner's Method) & Error-Detecting CRC Codes",
            "application": "Fast algebraic evaluation in signal processing, graphics, and polynomial checksums",
            "example": (
                f"Evaluating P(x) = {poly_str} at x = {a} via synthetic division requires only {max(degree, 0)} "
                f"multiplications and additions to obtain remainder {remainder_sympy}."
                + (
                    f" Because P({a}) = 0, (x - {a}) divides P(x) cleanly — the exact principle behind polynomial error checks."
                    if is_factor
                    else f" Non-zero remainder {remainder_sympy} indicates x = {a} is not a root (or signals a non-zero checksum residue)."
                )
            ),
            "why_useful": (
                "The Remainder Theorem reduces polynomial division by (x - a) to O(deg P) Horner evaluation, avoiding costly long division."
            ),
            "cs_engineering_connection": (
                "Used in Cyclic Redundancy Checks (CRC) for Ethernet/Wi-Fi packets, Reed-Solomon QR error correction, and GPU curve rendering."
            ),
        }

        # Sample points for plotting P(x)
        x_vals = list(range(a - 5, a + 6))
        y_vals = [int(poly_expr.subs(x, xv)) for xv in x_vals]

        return build_response(
            topic="Polynomial Remainder Theorem",
            inputs={"mode": "remainder", "coefficients": coeffs, "a": a},
            result={
                "primary": str(remainder_sympy),
                "summary": summary,
                "polynomial": poly_str,
                "degree": degree,
                "remainder": remainder_sympy,
                "quotient": str(q_expr).replace("**", "^"),
                "is_factor": is_factor,
            },
            formula="P(x) = (x - a)·Q(x) + P(a)",
            steps=steps,
            explanation=(
                f"By the Polynomial Remainder Theorem, dividing P(x) = {poly_str} by (x - {a}) leaves exact remainder "
                f"P({a}) = {remainder_sympy}."
            ),
            real_life=real_life,
            simulation={
                "mode": "polynomial_plot",
                "x_values": x_vals,
                "y_values": y_vals,
                "highlight_x": a,
                "highlight_y": remainder_sympy,
                "label": f"P({a}) = {remainder_sympy}",
            },
            related_concepts=[
                "Factor Theorem",
                "Horner's Method",
                "Polynomial Congruences P(x) ≡ 0 (mod n)",
                "Reed-Solomon Error Correction",
            ],
        )

    # mode == 'solve'
    eval_x = parse_int(data.get("eval_x", 0), "eval_x") if data.get("eval_x") not in (None, "") else 0
    modulus_raw = data.get("n")
    n = validate_modulus(parse_int(modulus_raw, "n"), "n") if modulus_raw not in (None, "") else None

    factored_expr = sp.factor(poly_expr)
    eval_val = int(poly_expr.subs(x, eval_x))

    # Ordinary roots over C / Q
    ordinary_roots_list: List[str] = []
    if degree == 0:
        ordinary_roots_list = ["No roots (non-zero constant)" if coeffs[0] != 0 else "All real/complex numbers (zero polynomial)"]
    elif degree <= 4:
        roots_dict = sp.roots(poly_expr, x)
        for root_val, mult in roots_dict.items():
            simplified = sp.simplify(root_val)
            approx = complex(simplified.evalf())
            if abs(approx.imag) < 1e-12:
                approx_str = f"{approx.real:.4g}"
            else:
                approx_str = f"{approx.real:.4g}{'+' if approx.imag >= 0 else ''}{approx.imag:.4g}i"
            mult_note = f" (multiplicity {mult})" if mult > 1 else ""
            ordinary_roots_list.append(f"{simplified} ≈ {approx_str}{mult_note}")
    else:
        nroots = sp.Poly(coeffs, x).nroots()
        ordinary_roots_list = [str(sp.N(r, 5)) for r in nroots]

    modular_roots: List[int] = []
    if n is not None:
        if n > 2000:
            raise ValidationError("For modular root enumeration P(x) ≡ 0 (mod n), please choose n ≤ 2000.")
        for candidate in range(n):
            # Evaluate polynomial modulo n using Horner's method for exact speed
            acc = 0
            for c in coeffs:
                acc = (acc * candidate + c) % n
            if acc == 0:
                modular_roots.append(candidate)

    steps = [
        f"Original polynomial: P(x) = {poly_str}, Degree = {degree}.",
        f"Factorization over rationals: {str(factored_expr).replace('**', '^')}.",
        f"Evaluation at x = {eval_x}: P({eval_x}) = {eval_val}.",
        f"Ordinary algebraic roots (solving P(x) = 0 over ℝ/ℂ): {', '.join(ordinary_roots_list) if ordinary_roots_list else 'None found'}.",
    ]
    if n is not None:
        mod_str = ", ".join(str(r) for r in modular_roots) if modular_roots else "None"
        steps.append(
            f"Modular congruence P(x) ≡ 0 (mod {n}): testing residues 0..{n - 1} yields solutions: {mod_str}."
        )
        steps.append(
            "Key distinction: Ordinary roots satisfy P(x) = 0 in ℝ/ℂ, whereas modular solutions only require P(x) to be divisible by n."
        )

    summary = f"P({eval_x}) = {eval_val}" + (
        f" | Mod {n} roots: {modular_roots if modular_roots else 'None'}" if n is not None else ""
    )

    real_life = {
        "title": "Secret Sharing, Finite-Field Algebra & Control Systems",
        "application": "Polynomial root finding in engineering stability and modular polynomials in cryptography",
        "example": (
            f"For P(x) = {poly_str} (degree {degree}), P({eval_x}) = {eval_val}. "
            + (
                f"Over integers modulo {n}, P(x) ≡ 0 (mod {n}) has {len(modular_roots)} solution(s) {modular_roots}, "
                f"demonstrating how modular arithmetic can yield fewer or even MORE roots than the degree {degree} when {n} is composite."
                if n is not None
                else "Its ordinary roots determine system resonances/zeros in engineering models, while factoring reveals irreducible components."
            )
        ),
        "why_useful": (
            "Distinguishing continuous real/complex roots from discrete modular roots is vital: engineering physics uses ℝ/ℂ roots, "
            "while cryptography and error-correcting codes rely on modular polynomial arithmetic."
        ),
        "cs_engineering_connection": (
            "Used in Shamir's Secret Sharing (Lagrange polynomial interpolation mod p), Reed-Solomon coding, and control-system pole analysis."
        ),
    }

    x_vals = list(range(eval_x - 5, eval_x + 6))
    y_vals = [int(poly_expr.subs(x, xv)) for xv in x_vals]

    return build_response(
        topic="Polynomial Solver & Modular Congruences",
        inputs={"mode": "solve", "coefficients": coeffs, "eval_x": eval_x, "n": n},
        result={
            "primary": str(eval_val),
            "summary": summary,
            "polynomial": poly_str,
            "degree": degree,
            "factored": str(factored_expr).replace("**", "^"),
            "evaluation": eval_val,
            "ordinary_roots": ordinary_roots_list,
            "modular_roots": modular_roots if n is not None else None,
        },
        formula="P(x) = Σ cᵢxⁱ = 0  vs  P(x) ≡ 0 (mod n)",
        steps=steps,
        explanation=(
            f"P(x) = {poly_str} has degree {degree}, factors as {str(factored_expr).replace('**', '^')}, "
            f"and evaluates to {eval_val} at x = {eval_x}."
        ),
        real_life=real_life,
        simulation={
            "mode": "polynomial_plot",
            "x_values": x_vals,
            "y_values": y_vals,
            "highlight_x": eval_x,
            "highlight_y": eval_val,
            "modular_roots": modular_roots if n is not None else [],
            "modulus": n,
            "label": summary,
        },
        related_concepts=[
            "Remainder Theorem",
            "Lagrange's Theorem (Polynomials mod prime p)",
            "Shamir's Secret Sharing",
            "Linear Congruences",
        ],
    )
