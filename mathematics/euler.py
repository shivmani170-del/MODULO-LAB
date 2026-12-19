"""Module 8: Euler's Theorem and Euler's Totient Function φ(n)."""

from __future__ import annotations

import math
from typing import Any, Dict, List

from .common import (
    ValidationError,
    build_response,
    factorize_integer,
    mod_pow_steps,
    parse_int,
    validate_modulus,
)


def calculate_euler(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Verify Euler's Theorem: a^φ(n) ≡ 1 (mod n) when gcd(a, n) = 1.
    Computes prime factorization of n, φ(n), gcd(a, n), and modular exponentiation.
    """
    a = parse_int(data.get("a"), "a")
    n = validate_modulus(parse_int(data.get("n"), "n"), "n", min_value=2)
    if n > 10**15:
        raise ValidationError("Please enter n ≤ 10^15 for instantaneous factorization.")

    factors = factorize_integer(n)
    # φ(n) = Π p^(e-1) * (p - 1)
    phi = 1
    factor_terms: List[str] = []
    phi_terms: List[str] = []
    for p, exp in sorted(factors.items()):
        phi *= (p ** (exp - 1)) * (p - 1)
        factor_terms.append(f"{p}^{exp}" if exp > 1 else f"{p}")
        phi_terms.append(f"({p}^{exp} - {p}^{exp - 1})" if exp > 1 else f"({p} - 1)")

    g = math.gcd(a, n)
    coprime = g == 1
    result_val, trace = mod_pow_steps(a, phi, n)

    steps: List[str] = [
        f"Given a = {a} and n = {n}.",
        f"Prime factorization of n: {n} = {' × '.join(factor_terms)}.",
        f"Euler's totient φ({n}) = {' × '.join(phi_terms)} = {phi}.",
        f"Check coprimality: gcd({a}, {n}) = {g}.",
    ]

    if coprime:
        steps.append(f"Since gcd({a}, {n}) = 1, Euler's Theorem applies: {a}^φ({n}) ≡ 1 (mod {n}).")
        steps.append(f"Compute {a}^{phi} mod {n} via binary exponentiation = {result_val}.")
        steps.append(f"Verification: {a}^{phi} ≡ {result_val} (mod {n}) ✓.")
        summary = f"φ({n}) = {phi},  {a}^{phi} ≡ {result_val} (mod {n}) ✓"
        explanation = (
            f"There are φ({n}) = {phi} integers in {{1, ..., {n - 1}}} coprime to {n}. "
            f"Because gcd({a}, {n}) = 1, multiplying those coprime residues by {a} permutes them, forcing {a}^{phi} ≡ 1 (mod {n})."
        )
    else:
        steps.append(
            f"Note: gcd({a}, {n}) = {g} ≠ 1, so {a} and {n} are NOT coprime — Euler's Theorem hypothesis is not met."
        )
        steps.append(f"Direct computation still gives {a}^{phi} mod {n} = {result_val} (not 1).")
        summary = f"φ({n}) = {phi},  gcd({a}, {n}) = {g} ≠ 1 → {a}^{phi} ≡ {result_val} (mod {n})"
        explanation = (
            f"Euler's Theorem requires gcd(a, n) = 1. Here gcd({a}, {n}) = {g} > 1, so {a} shares a prime factor with {n} "
            f"and {a}^{phi} mod {n} = {result_val} ≠ 1."
        )

    real_life = {
        "title": "RSA Public-Key Cryptography & Modular Exponent Reduction",
        "application": "Guaranteeing RSA decryption recovers the original plaintext message",
        "example": (
            f"In RSA with modulus n = {n}, φ({n}) = {phi} defines the cyclic order of the multiplicative group (ℤ/{n}ℤ)*. "
            + (
                f"Because {a}^{phi} ≡ 1 (mod {n}), choosing public/private keys with e·d ≡ 1 (mod {phi}) guarantees "
                f"({a}^e)^d = {a}^(k·{phi} + 1) ≡ {a} (mod {n}), recovering message {a % n}."
                if coprime
                else f"When a = {a} shares factor {g} with n = {n}, Euler's theorem doesn't directly apply, though RSA still recovers messages via CRT on prime factors."
            )
        ),
        "why_useful": (
            "Euler's theorem allows enormous exponents modulo n to be reduced modulo φ(n) and provides the mathematical proof that RSA decryption works."
        ),
        "cs_engineering_connection": (
            "Core theorem behind RSA encryption/decryption, digital signatures, and modular exponent reduction in cryptographic libraries."
        ),
    }

    return build_response(
        topic="Euler's Theorem",
        inputs={"a": a, "n": n},
        result={
            "primary": str(result_val),
            "summary": summary,
            "phi": phi,
            "gcd": g,
            "coprime": coprime,
            "power_mod": result_val,
            "theorem_verified": coprime and result_val == 1,
            "prime_factors": factors,
        },
        formula="a^φ(n) ≡ 1 (mod n)  when gcd(a, n) = 1",
        steps=steps,
        explanation=explanation,
        real_life=real_life,
        simulation={
            "mode": "euler_totient",
            "a": a,
            "n": n,
            "phi": phi,
            "gcd": g,
            "coprime": coprime,
            "result": result_val,
            "trace": trace[:24],
            "coprimes_sample": [k for k in range(1, min(n, 60) + 1) if math.gcd(k, n) == 1],
        },
        related_concepts=[
            "Fermat's Little Theorem (prime special case φ(p) = p - 1)",
            "RSA Encryption & Decryption",
            "Euler's Totient Function φ(n)",
        ],
    )
