"""Automated tests for CRT, Euler's Theorem, Wilson's Theorem, and Fermat's Little Theorem."""

from mathematics.chinese_remainder import solve_chinese_remainder
from mathematics.euler import calculate_euler
from mathematics.fermat import calculate_fermat
from mathematics.wilson import calculate_wilson


def test_chinese_remainder_theorem():
    res = solve_chinese_remainder({
        "congruences": [{"r": 2, "m": 3}, {"r": 3, "m": 5}]
    })
    assert res["result"]["has_solution"] is True
    assert res["result"]["solution"] == 8
    assert res["result"]["modulus"] == 15

    # Compatible non-coprime moduli: x ≡ 1 (mod 4), x ≡ 3 (mod 6) -> x ≡ 9 (mod 12)
    non_coprime = solve_chinese_remainder({
        "congruences": [{"r": 1, "m": 4}, {"r": 3, "m": 6}]
    })
    assert non_coprime["result"]["has_solution"] is True
    assert non_coprime["result"]["solution"] == 9
    assert non_coprime["result"]["modulus"] == 12

    # Incompatible system: x ≡ 1 (mod 4), x ≡ 2 (mod 6)
    incompat = solve_chinese_remainder({
        "congruences": [{"r": 1, "m": 4}, {"r": 2, "m": 6}]
    })
    assert incompat["result"]["has_solution"] is False


def test_euler_theorem():
    res = calculate_euler({"a": 3, "n": 10})
    assert res["result"]["phi"] == 4
    assert res["result"]["gcd"] == 1
    assert res["result"]["power_mod"] == 1
    assert res["result"]["theorem_verified"] is True


def test_wilson_theorem():
    prime_res = calculate_wilson({"p": 5})
    assert prime_res["result"]["is_prime"] is True
    assert prime_res["result"]["factorial_mod_p"] == 4
    assert prime_res["result"]["wilson_holds"] is True

    comp_res = calculate_wilson({"p": 6})
    assert comp_res["result"]["is_prime"] is False
    assert comp_res["result"]["wilson_holds"] is False


def test_fermat_little_theorem():
    res = calculate_fermat({"a": 2, "p": 7})
    assert res["result"]["is_prime"] is True
    assert res["result"]["power_pm1_mod_p"] == 1
    assert res["result"]["theorem_verified"] is True

    # Fermat pseudoprime: 341 = 11 * 31
    pseudo = calculate_fermat({"a": 2, "p": 341})
    assert pseudo["result"]["is_prime"] is False
    assert pseudo["result"]["power_pm1_mod_p"] == 1
    assert pseudo["result"]["theorem_verified"] is False
