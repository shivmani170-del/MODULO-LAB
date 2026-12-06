"""Modules 11 & 12: RSA Key Generation, Encryption, and Decryption Laboratory."""

from __future__ import annotations

import math
from typing import Any, Dict, List

from .common import (
    ValidationError,
    build_response,
    check_prime,
    extended_gcd,
    mod_pow_steps,
    parse_int,
)

RSA_DISCLAIMER = (
    "Educational Textbook RSA Notice: Small primes and raw unpadded numbers (M^e mod n) are used here solely to "
    "demonstrate the mathematics. Real-world RSA requires 2048-bit+ primes, cryptographically secure random generation, "
    "and randomized padding schemes such as OAEP (Optimal Asymmetric Encryption Padding) to resist algebraic attacks."
)


def _choose_default_e(phi: int) -> int:
    for candidate in (17, 65537, 3, 5, 7, 11, 13, 19, 23, 29, 31):
        if 1 < candidate < phi and math.gcd(candidate, phi) == 1:
            return candidate
    for candidate in range(3, phi, 2):
        if math.gcd(candidate, phi) == 1:
            return candidate
    raise ValidationError(f"Could not find a valid public exponent e with 1 < e < {phi} and gcd(e, φ(n)) = 1.")


def rsa_generate(data: Dict[str, Any]) -> Dict[str, Any]:
    """Generate RSA public and private keys from user-supplied primes p and q (and optional e)."""
    p = parse_int(data.get("p"), "p")
    q = parse_int(data.get("q"), "q")

    if p < 2 or not check_prime(p):
        raise ValidationError(f"p = {p} is NOT a prime number. Both p and q must be prime.")
    if q < 2 or not check_prime(q):
        raise ValidationError(f"q = {q} is NOT a prime number. Both p and q must be prime.")
    if p == q:
        raise ValidationError("p and q must be distinct prime numbers (p ≠ q).")

    n = p * q
    if n < 6:
        raise ValidationError("Product n = p × q is too small to form a valid RSA modulus (φ(n) must exceed 2).")
    phi = (p - 1) * (q - 1)
    if phi <= 2:
        raise ValidationError("φ(n) = (p - 1)(q - 1) must be greater than 2 so a public exponent e > 1 exists.")

    raw_e = data.get("e")
    if raw_e is None or (isinstance(raw_e, str) and raw_e.strip() == ""):
        e = _choose_default_e(phi)
        e_mode = "auto-selected"
    else:
        e = parse_int(raw_e, "e")
        if not (1 < e < phi):
            raise ValidationError(f"Public exponent e must satisfy 1 < e < φ(n) ({phi}). Got e = {e}.")
        if math.gcd(e, phi) != 1:
            raise ValidationError(f"Invalid e = {e}: gcd({e}, {phi}) = {math.gcd(e, phi)} ≠ 1. e must be coprime to φ(n).")
        e_mode = "user-selected"

    g, x, _, _ = extended_gcd(e, phi)
    assert g == 1
    d = x % phi

    steps = [
        f"Step 1 (Validate Primes): p = {p} (prime ✓), q = {q} (prime ✓), p ≠ q.",
        f"Step 2 (Modulus): n = p × q = {p} × {q} = {n}.",
        f"Step 3 (Euler's Totient): φ(n) = (p - 1)(q - 1) = {p - 1} × {q - 1} = {phi}.",
        f"Step 4 (Public Exponent, {e_mode}): e = {e}, satisfying 1 < {e} < {phi} and gcd({e}, {phi}) = 1.",
        f"Step 5 (Private Exponent via Extended GCD): Solve {e}·d ≡ 1 (mod {phi}) → d = {d}.",
        f"Step 6 (Verify Key Pair): ({e} × {d}) mod {phi} = {(e * d) % phi} ✓.",
        f"Step 7 (Keys): Public Key = ({e}, {n}),  Private Key = ({d}, {n}).",
    ]

    real_life = {
        "title": "HTTPS/TLS Digital Certificates & Secure Key Exchange",
        "application": "Asymmetric key-pair generation for encrypted web communication and digital signatures",
        "example": (
            f"Publishing Public Key ({e}, {n}) lets anyone encrypt a numeric message M < {n} via M^{e} mod {n}, "
            f"while only the holder of Private Key ({d}, {n}) can invert it. Recovering d without knowing "
            f"p = {p} and q = {q} requires factoring n = {n} — computationally infeasible when primes have hundreds of digits."
        ),
        "why_useful": (
            "Solves the key-distribution problem: two parties can communicate securely over an untrusted network without sharing a secret key beforehand."
        ),
        "cs_engineering_connection": (
            "Used in TLS/SSL certificates, SSH authentication, code signing, and PGP email security. " + RSA_DISCLAIMER
        ),
    }

    return build_response(
        topic="RSA Key Generation",
        inputs={"p": p, "q": q, "e": e},
        result={
            "primary": f"Public ({e}, {n}) | Private ({d}, {n})",
            "summary": f"n = {n}, φ(n) = {phi}, e = {e}, d = {d}",
            "p": p,
            "q": q,
            "n": n,
            "phi": phi,
            "e": e,
            "d": d,
            "public_key": [e, n],
            "private_key": [d, n],
            "disclaimer": RSA_DISCLAIMER,
        },
        formula="n = p·q,  φ(n) = (p-1)(q-1),  e·d ≡ 1 (mod φ(n))",
        steps=steps,
        explanation=(
            f"Generated RSA keys using primes p = {p} and q = {q}. Public exponent e = {e} and private exponent d = {d} "
            f"are modular inverses modulo φ({n}) = {phi}."
        ),
        real_life=real_life,
        simulation={
            "mode": "rsa_pipeline",
            "stage": "keygen",
            "p": p,
            "q": q,
            "n": n,
            "phi": phi,
            "e": e,
            "d": d,
        },
        related_concepts=[
            "Euler's Theorem a^φ(n) ≡ 1 (mod n)",
            "Extended Euclidean Algorithm",
            "Prime Factorization Hardness",
        ],
    )


def rsa_encrypt(data: Dict[str, Any]) -> Dict[str, Any]:
    """Encrypt numerical message M using RSA public key (e, n): C = M^e mod n."""
    m = parse_int(data.get("m"), "m")
    e = parse_int(data.get("e"), "e")
    n = parse_int(data.get("n"), "n")

    if n < 6:
        raise ValidationError(f"Invalid RSA modulus n = {n}.")
    if e < 2:
        raise ValidationError(f"Public exponent e must be at least 2 (got {e}).")
    if not (0 <= m < n):
        raise ValidationError(f"Message M must satisfy 0 ≤ M < n ({n}). Got M = {m}.")

    c, trace = mod_pow_steps(m, e, n)

    steps: List[str] = [
        f"Public Key: (e, n) = ({e}, {n}), Message M = {m} (valid: 0 ≤ {m} < {n}).",
        f"Encryption formula: C = M^e mod n = {m}^{e} mod {n}.",
        f"Compute using Python pow({m}, {e}, {n}) via binary square-and-multiply ({len(bin(e)[2:])} bit steps):",
    ]
    for item in trace[:10]:
        steps.append(f"  Bit {item.get('bit', '-')}: {item['action']}")
    steps.append(f"Ciphertext C = {c}.")

    real_life = {
        "title": "Encrypted Session-Key Transport & Digital Sealing",
        "application": "Protecting sensitive numeric payloads (such as AES session keys) over public networks",
        "example": (
            f"Original integer M = {m} is transformed into ciphertext C = {c} using public key ({e}, {n}). "
            f"An eavesdropper seeing C = {c}, e = {e}, and n = {n} cannot efficiently invert C^{1}/{e} mod {n} without d."
        ),
        "why_useful": (
            "Enables anyone with the public key to lock a message into an unintelligible residue C mod n that only the private key can unlock."
        ),
        "cs_engineering_connection": (
            "In real HTTPS handshakes, RSA (with OAEP padding) encrypts or authenticates symmetric session keys. " + RSA_DISCLAIMER
        ),
    }

    return build_response(
        topic="RSA Encryption",
        inputs={"m": m, "e": e, "n": n},
        result={
            "primary": str(c),
            "summary": f"C = {m}^{e} mod {n} = {c}",
            "message": m,
            "ciphertext": c,
            "e": e,
            "n": n,
            "disclaimer": RSA_DISCLAIMER,
        },
        formula="C = M^e mod n",
        steps=steps,
        explanation=f"Ciphertext C = {c} is computed efficiently via modular exponentiation without overflow.",
        real_life=real_life,
        simulation={
            "mode": "rsa_pipeline",
            "stage": "encrypt",
            "m": m,
            "e": e,
            "n": n,
            "c": c,
            "trace": trace[:24],
        },
        related_concepts=[
            "Modular Exponentiation",
            "RSA Decryption C^d mod n",
            "OAEP Padding in Production RSA",
        ],
    )


def rsa_decrypt(data: Dict[str, Any]) -> Dict[str, Any]:
    """Decrypt ciphertext C using RSA private key (d, n): M = C^d mod n."""
    c = parse_int(data.get("c"), "c")
    d = parse_int(data.get("d"), "d")
    n = parse_int(data.get("n"), "n")
    expected_m_raw = data.get("expected_m")
    expected_m = parse_int(expected_m_raw, "expected_m") if expected_m_raw not in (None, "") else None

    if n < 6:
        raise ValidationError(f"Invalid RSA modulus n = {n}.")
    if d < 1:
        raise ValidationError(f"Private exponent d must be positive (got {d}).")
    if not (0 <= c < n):
        raise ValidationError(f"Ciphertext C must satisfy 0 ≤ C < n ({n}). Got C = {c}.")

    m_recovered, trace = mod_pow_steps(c, d, n)
    verified = (m_recovered == expected_m) if expected_m is not None else None

    steps: List[str] = [
        f"Private Key: (d, n) = ({d}, {n}), Ciphertext C = {c} (valid: 0 ≤ {c} < {n}).",
        f"Decryption formula: M = C^d mod n = {c}^{d} mod {n}.",
        f"Compute using Python pow({c}, {d}, {n}) ({len(bin(d)[2:])} bit steps):",
    ]
    for item in trace[:10]:
        steps.append(f"  Bit {item.get('bit', '-')}: {item['action']}")
    steps.append(f"Recovered Plaintext M = {m_recovered}.")
    if verified is not None:
        steps.append(
            f"Verification against original message {expected_m}: "
            + ("MATCH ✓ (Original message recovered!)" if verified else f"MISMATCH (got {m_recovered} ≠ {expected_m})")
        )

    real_life = {
        "title": "Private-Key Decryption & Euler's Theorem in Action",
        "application": "Recovering encrypted payloads exclusively with the secret exponent d",
        "example": (
            f"Raising ciphertext C = {c} to private exponent d = {d} modulo {n} recovers M = {m_recovered}. "
            f"By Euler's Theorem and e·d ≡ 1 (mod φ({n})), the encryption exponent e is mathematically undone."
        ),
        "why_useful": (
            "Demonstrates how modular exponentiation acts as a trapdoor function: easy forward with e, invertible only with d."
        ),
        "cs_engineering_connection": (
            "Production RSA implementations accelerate C^d mod n roughly 4× using the Chinese Remainder Theorem (mod p and mod q). " + RSA_DISCLAIMER
        ),
    }

    return build_response(
        topic="RSA Decryption",
        inputs={"c": c, "d": d, "n": n, "expected_m": expected_m},
        result={
            "primary": str(m_recovered),
            "summary": f"M = {c}^{d} mod {n} = {m_recovered}",
            "ciphertext": c,
            "recovered_message": m_recovered,
            "verified": verified,
            "d": d,
            "n": n,
            "disclaimer": RSA_DISCLAIMER,
        },
        formula="M = C^d mod n  (since C^d ≡ M^(e·d) ≡ M (mod n))",
        steps=steps,
        explanation=(
            f"Applying private exponent d = {d} modulo {n} to ciphertext {c} yields M = {m_recovered}"
            + (", matching the original message." if verified else ".")
        ),
        real_life=real_life,
        simulation={
            "mode": "rsa_pipeline",
            "stage": "decrypt",
            "c": c,
            "d": d,
            "n": n,
            "m": m_recovered,
            "verified": verified,
            "trace": trace[:24],
        },
        related_concepts=[
            "Euler's Theorem",
            "Chinese Remainder Theorem (CRT-RSA)",
            "Extended Euclidean Algorithm",
        ],
    )
