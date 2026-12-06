"""Application 6: ISBN-10 Check Digit Calculation and Verification (Modulo 11)."""

from __future__ import annotations

from typing import Any, Dict, List

from mathematics.common import ValidationError, build_response


def _clean_isbn(raw: Any) -> str:
    if raw is None:
        raise ValidationError("Please enter an ISBN-10 string (9 digits to generate, or 10 characters to verify).")
    cleaned = str(raw).strip().replace("-", "").replace(" ", "").upper()
    if not cleaned:
        raise ValidationError("ISBN input cannot be empty.")
    return cleaned


def calculate_isbn(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    ISBN-10 using modulo 11:
    - mode='generate' (or 9 digits): compute 10th check digit d10 such that
      sum_{i=1..10} (11 - i) * d_i ≡ 0 (mod 11).
    - mode='verify' (or 10 chars): verify whether the full ISBN-10 satisfies the mod 11 checksum.
    """
    cleaned = _clean_isbn(data.get("isbn"))
    mode = str(data.get("mode", "auto")).strip().lower()
    if mode == "auto":
        if len(cleaned) == 9:
            mode = "generate"
        elif len(cleaned) == 10:
            mode = "verify"
        else:
            raise ValidationError(
                f"Enter exactly 9 digits to compute a check digit, or 10 characters to verify an ISBN-10 (got {len(cleaned)})."
            )

    if mode == "generate":
        if len(cleaned) != 9 or not cleaned.isdigit():
            raise ValidationError("To generate an ISBN-10 check digit, provide exactly 9 numeric digits (0–9).")
        digits = [int(ch) for ch in cleaned]
        weights = list(range(10, 1, -1))  # 10, 9, ..., 2
        terms = [w * d for w, d in zip(weights, digits)]
        weighted_sum = sum(terms)
        rem = weighted_sum % 11
        check_val = (11 - rem) % 11
        check_char = "X" if check_val == 10 else str(check_val)
        full_isbn = cleaned + check_char
        total_with_check = weighted_sum + check_val

        steps = [
            f"First 9 digits: {cleaned}.",
            "Multiply digits by descending weights 10, 9, 8, 7, 6, 5, 4, 3, 2:",
            "  " + " + ".join(f"{w}×{d}" for w, d in zip(weights, digits)) + f" = {weighted_sum}.",
            f"Compute weighted sum modulo 11: {weighted_sum} mod 11 = {rem}.",
            f"Check digit d₁₀ = (11 - {rem}) mod 11 = {check_val}" + (" (represented as 'X')" if check_val == 10 else "") + ".",
            f"Complete ISBN-10: {full_isbn} (total weighted sum = {total_with_check}, {total_with_check} mod 11 = {total_with_check % 11}).",
        ]

        real_life = {
            "title": "Book Publishing, Barcodes & Single-Digit / Transposition Error Detection (Mod 11)",
            "application": "Generating self-checking book identifiers that catch scanning or typing mistakes",
            "example": (
                f"For prefix {cleaned}, the weighted sum is {weighted_sum} ≡ {rem} (mod 11), requiring check digit "
                f"'{check_char}' to form valid ISBN-10 {full_isbn}. Because 11 is prime, changing any single digit or "
                f"swapping two adjacent digits changes the mod-11 sum and is immediately caught!"
            ),
            "why_useful": (
                "Prime modulus 11 guarantees every non-zero weight difference is invertible, catching 100% of single-digit typos and adjacent transpositions."
            ),
            "cs_engineering_connection": (
                "Used in library/retail ISBN scanners, banking IBAN/Luhn check digits, and data-entry validation pipelines."
            ),
        }

        return build_response(
            topic="ISBN-10 Check Digit Generator (Modulo 11)",
            inputs={"mode": "generate", "isbn_prefix": cleaned},
            result={
                "primary": check_char,
                "summary": f"Check digit = '{check_char}' → Full ISBN-10: {full_isbn}",
                "check_digit": check_char,
                "full_isbn": full_isbn,
                "weighted_sum": weighted_sum,
                "mod_11": rem,
                "is_valid": True,
            },
            formula="d₁₀ = (11 - (Σᵢ₌₁⁹ (11 - i)·dᵢ mod 11)) mod 11  (10 → 'X')",
            steps=steps,
            explanation=(
                f"Weighted sum {weighted_sum} leaves remainder {rem} mod 11, so check digit '{check_char}' makes the 10-digit sum divisible by 11."
            ),
            real_life=real_life,
            simulation={
                "mode": "isbn_weights",
                "digits": digits + [check_val],
                "chars": list(full_isbn),
                "weights": list(range(10, 0, -1)),
                "terms": terms + [check_val],
                "total": total_with_check,
                "mod_11": 0,
                "is_valid": True,
            },
            related_concepts=[
                "Congruences Modulo Prime 11",
                "Linear Congruences ax ≡ b (mod 11)",
                "Error-Detecting Codes",
            ],
        )

    # mode == 'verify'
    if mode != "verify":
        raise ValidationError("ISBN mode must be 'auto', 'generate', or 'verify'.")
    if len(cleaned) != 10:
        raise ValidationError(f"To verify an ISBN-10, provide exactly 10 characters (got {len(cleaned)}).")
    if not cleaned[:9].isdigit():
        raise ValidationError("The first 9 characters of an ISBN-10 must be digits 0–9.")
    last = cleaned[9]
    if not (last.isdigit() or last == "X"):
        raise ValidationError("The 10th character of an ISBN-10 must be 0–9 or 'X'.")

    digits = [int(ch) for ch in cleaned[:9]] + [10 if last == "X" else int(last)]
    weights = list(range(10, 0, -1))
    terms = [w * d for w, d in zip(weights, digits)]
    total = sum(terms)
    rem = total % 11
    is_valid = rem == 0

    # Expected check digit from first 9 digits
    first9_sum = sum(terms[:9])
    expected_val = (11 - (first9_sum % 11)) % 11
    expected_char = "X" if expected_val == 10 else str(expected_val)

    steps = [
        f"Input ISBN-10: {cleaned}.",
        "Multiply each position by weights 10 down to 1 ('X' counts as 10):",
        "  " + " + ".join(f"{w}×{d}" for w, d in zip(weights, digits)) + f" = {total}.",
        f"Compute total modulo 11: {total} mod 11 = {rem}.",
        (
            "Remainder is 0 → VALID ISBN-10 ✓."
            if is_valid
            else f"Remainder is {rem} ≠ 0 → INVALID ISBN-10 ✗ (for prefix {cleaned[:9]}, expected check digit '{expected_char}')."
        ),
    ]

    real_life = {
        "title": "Automated Barcode & Inventory Validation (Modulo 11)",
        "application": "Instant client/server verification of entered book IDs before database lookup",
        "example": (
            f"Evaluating {cleaned} gives weighted sum {total} ≡ {rem} (mod 11). "
            + (
                "Since the residue is 0, the checksum confirms no single-digit error or adjacent swap occurred."
                if is_valid
                else f"Because {total} mod 11 = {rem} ≠ 0, the scanner rejects {cleaned} immediately without hitting the catalog database (expected check digit '{expected_char}')."
            )
        ),
        "why_useful": (
            "Instant O(1) modular checksums catch human data-entry errors before transactions or shipping labels are processed."
        ),
        "cs_engineering_connection": (
            "Used in POS barcode scanners, ISBN/ISSN registries, banking account checksums, and form validation."
        ),
    }

    return build_response(
        topic="ISBN-10 Verification (Modulo 11)",
        inputs={"mode": "verify", "isbn": cleaned},
        result={
            "primary": "VALID" if is_valid else "INVALID",
            "summary": f"ISBN {cleaned}: {'VALID (sum ≡ 0 mod 11)' if is_valid else f'INVALID (sum ≡ {rem} mod 11)'}",
            "is_valid": is_valid,
            "weighted_sum": total,
            "mod_11": rem,
            "expected_check_digit": expected_char,
        },
        formula="Valid ISBN-10  ⟺  Σᵢ₌₁¹⁰ (11 - i)·dᵢ ≡ 0 (mod 11)",
        steps=steps,
        explanation=(
            f"The weighted digit sum is {total}, which is {'divisible by 11' if is_valid else f'not divisible by 11 (remainder {rem})'}."
        ),
        real_life=real_life,
        simulation={
            "mode": "isbn_weights",
            "digits": digits,
            "chars": list(cleaned),
            "weights": weights,
            "terms": terms,
            "total": total,
            "mod_11": rem,
            "is_valid": is_valid,
        },
        related_concepts=[
            "Congruences Modulo Prime 11",
            "Error Detection & Checksums",
            "Modular Arithmetic",
        ],
    )
