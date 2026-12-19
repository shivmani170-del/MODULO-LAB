"""Module 10: Fermat's Little Theorem: a^(p - 1) ≡ 1 (mod p)."""

from __future__ import annotations

from typing import Any, Dict, List

from .common import build_response, check_prime, mod_pow_steps, parse_int, validate_modulus


def calculate_fermat(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Verify Fermat's Little Theorem:
    a^(p - 1) ≡ 1 (mod p) for prime p and p ∤ a (and a^p ≡ a (mod p) for all a).
    """
    a = parse_int(data.get("a"), "a")
    p = validate_modulus(parse_int(data.get("p"), "p"), "p", min_value=2)

    is_p_prime = check_prime(p)
    divides_a = (a % p) == 0

    res_pm1, trace = mod_pow_steps(a, p - 1, p)
    res_p, _ = mod_pow_steps(a, p, p)

    steps: List[str] = [
        f"Given base a = {a} and candidate prime p = {p}.",
        f"Primality check: {p} is {'PRIME' if is_p_prime else 'COMPOSITE'}.",
        f"Divisibility check: {a} mod {p} = {a % p} ({'p divides a' if divides_a else 'p does NOT divide a'}).",
        f"Compute {a}^({p} - 1) mod {p} = {a}^{p - 1} mod {p} using binary modular exponentiation:",
    ]
    for item in trace[:10]:
        steps.append(f"  Bit {item.get('bit', '-')}: {item['action']}")
    if len(trace) > 10:
        steps.append(f"  ... ({len(trace) - 10} more bit steps)")
    steps.append(f"Result: {a}^{p - 1} mod {p} = {res_pm1}, and {a}^{p} mod {p} = {res_p} (compare a mod p = {a % p}).")

    if is_p_prime and not divides_a:
        theorem_verified = res_pm1 == 1
        summary = f"{a}^{p - 1} ≡ {res_pm1} (mod {p}) ✓ (Fermat's Little Theorem holds)"
        explanation = (
            f"Because {p} is prime and {p} ∤ {a}, Fermat's Little Theorem guarantees {a}^{p - 1} ≡ 1 (mod {p}), "
            f"which also gives the modular inverse a⁻¹ ≡ a^({p} - 2) = {pow(a, p - 2, p)} (mod {p})."
        )
        mod_inv = pow(a, p - 2, p)
    elif is_p_prime and divides_a:
        theorem_verified = False
        summary = f"{p} divides {a}, so {a}^{p - 1} ≡ 0 (mod {p}), while {a}^{p} ≡ {a % p} (mod {p})"
        explanation = (
            f"Since {p} divides {a}, {a} ≡ 0 (mod {p}), so {a}^{p - 1} ≡ 0 (mod {p}). "
            f"However, the universal form a^p ≡ a (mod p) still holds ({res_p} ≡ {a % p})."
        )
        mod_inv = None
    else:
        theorem_verified = False
        if res_pm1 == 1:
            summary = f"Caution: {p} is COMPOSITE (Fermat pseudoprime to base {a}: {a}^{p - 1} ≡ 1 mod {p})"
            explanation = (
                f"{p} is composite, yet {a}^{p - 1} ≡ 1 (mod {p})! This makes {p} a Fermat pseudoprime to base {a} — "
                f"illustrating why Fermat's test alone can have rare false positives (e.g., Carmichael numbers)."
            )
        else:
            summary = f"{p} is COMPOSITE and {a}^{p - 1} ≡ {res_pm1} ≠ 1 (mod {p}) — witness to compositeness!"
            explanation = (
                f"Because {a}^{p - 1} mod {p} = {res_pm1} ≠ 1, {a} is a Fermat witness proving {p} is composite."
            )
        mod_inv = None

    real_life = {
        "title": "Fast Modular Inverses, Primality Testing & Cryptographic Arithmetic",
        "application": "Computing modular inverses modulo primes and detecting composite numbers in cryptography",
        "example": (
            f"With p = {p} and a = {a}, modular exponentiation evaluates {a}^{p - 1} mod {p} = {res_pm1} in only "
            f"{len(bin(p - 1)) - 2} binary steps. "
            + (
                f"Since {p} is prime and {p} ∤ {a}, Fermat's theorem immediately gives {a}⁻¹ ≡ {a}^{p - 2} ≡ {mod_inv} (mod {p}), "
                f"which is widely used in finite-field cryptography and Diffie-Hellman."
                if mod_inv is not None
                else f"Testing whether a^(n-1) ≡ 1 (mod n) is the basis of the Fermat primality test used before generating RSA/ECC keys."
            )
        ),
        "why_useful": (
            "Reduces gigantic prime-modulus exponents and gives an O(log p) way to compute inverses mod p without division."
        ),
        "cs_engineering_connection": (
            "Used in Diffie-Hellman key exchange, elliptic-curve finite-field inversion (F_p), and primality screening (Fermat / Miller-Rabin)."
        ),
    }

    return build_response(
        topic="Fermat's Little Theorem",
        inputs={"a": a, "p": p},
        result={
            "primary": str(res_pm1),
            "summary": summary,
            "is_prime": is_p_prime,
            "divides_a": divides_a,
            "power_pm1_mod_p": res_pm1,
            "power_p_mod_p": res_p,
            "modular_inverse": mod_inv,
            "theorem_verified": theorem_verified,
        },
        formula="a^(p - 1) ≡ 1 (mod p)  for prime p with p ∤ a",
        steps=steps,
        explanation=explanation,
        real_life=real_life,
        simulation={
            "mode": "mod_pow",
            "base": a,
            "exponent": p - 1,
            "modulus": p,
            "remainder": res_pm1,
            "trace": trace[:24],
            "label": f"{a}^{p - 1} mod {p} = {res_pm1}",
        },
        related_concepts=[
            "Euler's Theorem (generalization to composite n)",
            "Wilson's Theorem",
            "Modular Exponentiation in RSA",
        ],
    )
