"""Module 9: Wilson's Theorem: (p - 1)! ≡ -1 (mod p) iff p is prime."""

from __future__ import annotations

from typing import Any, Dict, List

from .common import ValidationError, build_response, check_prime, parse_int, validate_modulus


def calculate_wilson(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Evaluate (p - 1)! mod p efficiently using modular multiplication
    and verify Wilson's primality characterization theorem.
    """
    p = validate_modulus(parse_int(data.get("p"), "p"), "p", min_value=2)
    if p > 50000:
        raise ValidationError("Please enter p ≤ 50,000 for responsive factorial modulo computation.")

    is_p_prime = check_prime(p)
    fact_mod = 1
    trace: List[Dict[str, int]] = []
    for k in range(2, p):
        fact_mod = (fact_mod * k) % p
        if k <= 15 or k == p - 1:
            trace.append({"k": k, "running_mod": fact_mod})

    expected_wilson = p - 1  # -1 mod p
    wilson_holds = fact_mod == expected_wilson
    signed_equiv = -1 if wilson_holds else fact_mod

    steps: List[str] = [
        f"Check integer n = {p}.",
        f"Primality test: {p} is {'PRIME' if is_p_prime else 'COMPOSITE'}.",
        f"Compute ({p} - 1)! mod {p} = {p - 1}! mod {p} iteratively reducing modulo {p} at every step:",
    ]
    for row in trace[:12]:
        steps.append(f"  {row['k']}! mod {p} = {row['running_mod']}")
    if p - 1 > 15:
        steps.append(f"  ... continued modular multiplication up to {p - 1}! mod {p} = {fact_mod}.")

    if wilson_holds:
        steps.append(f"Since {fact_mod} ≡ -1 (mod {p}), Wilson's criterion holds → {p} is confirmed prime.")
        summary = f"({p} - 1)! mod {p} = {fact_mod} ≡ -1 (mod {p}) ✓ ({p} is Prime)"
        explanation = (
            f"For prime p = {p}, every residue in {{2, ..., {p - 2}}} pairs uniquely with its distinct multiplicative "
            f"inverse, multiplying to 1, leaving only {p - 1} ≡ -1 (mod {p})."
        )
    else:
        steps.append(
            f"Result {fact_mod} ≢ -1 (mod {p}) (not equal to {p - 1}), confirming {p} is composite."
        )
        summary = f"({p} - 1)! mod {p} = {fact_mod} ≢ -1 (mod {p}) ({p} is Composite)"
        explanation = (
            f"For composite {p}, factors of {p} appear inside ({p} - 1)!, causing ({p} - 1)! mod {p} = {fact_mod} "
            f"(0 for all composites except 4, where 3! mod 4 = 2)."
        )

    real_life = {
        "title": "Exact Prime Characterization & Number-Theoretic Verification",
        "application": "Necessary-and-sufficient primality criterion and modular factorial theory",
        "example": (
            f"Testing p = {p} yields ({p} - 1)! mod {p} = {fact_mod}. "
            + (
                f"Because this equals {p - 1} (≡ -1 mod {p}), it mathematically characterizes {p} as prime."
                if wilson_holds
                else f"Because this is {fact_mod} ≠ {p - 1}, it proves {p} is composite."
            )
            + " Note: While exact, computing (p - 1)! requires O(p) multiplications, so cryptographic systems use "
            "fast probabilistic/deterministic tests (like Miller-Rabin) for large primes."
        ),
        "why_useful": (
            "Wilson's theorem is one of the rare elementary formulas that gives an exact if-and-only-if condition for primality, "
            "and underpins factorial congruence identities (such as ((p-1)/2)!² ≡ ±1 mod p)."
        ),
        "cs_engineering_connection": (
            "Used in theoretical computer science, prime-characterization proofs, and benchmarking modular multiplication complexity vs Miller-Rabin."
        ),
    }

    return build_response(
        topic="Wilson's Theorem",
        inputs={"p": p},
        result={
            "primary": str(fact_mod),
            "summary": summary,
            "is_prime": is_p_prime,
            "factorial_mod_p": fact_mod,
            "signed_residue": signed_equiv,
            "wilson_holds": wilson_holds,
        },
        formula="(p - 1)! ≡ -1 (mod p)  ⟺  p is prime",
        steps=steps,
        explanation=explanation,
        real_life=real_life,
        simulation={
            "mode": "wilson_factorial",
            "p": p,
            "is_prime": is_p_prime,
            "factorial_mod_p": fact_mod,
            "trace": trace,
        },
        related_concepts=[
            "Fermat's Little Theorem",
            "Euler's Theorem",
            "Multiplicative Inverses Modulo p",
            "Miller-Rabin Primality Testing",
        ],
    )
