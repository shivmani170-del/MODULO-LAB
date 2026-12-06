"""Automated tests for modular arithmetic, congruences, linear congruences, polynomials, and Diophantine equations."""

import pytest

from mathematics.common import ValidationError
from mathematics.congruences import check_congruence
from mathematics.diophantine import solve_diophantine
from mathematics.linear_congruences import solve_linear_congruence
from mathematics.modular import calculate_modular
from mathematics.polynomial import solve_polynomial


def test_modular_known_values():
    res = calculate_modular({"operation": "mod", "a": 17, "n": 5})
    assert res["result"]["remainder"] == 2
    assert res["result"]["quotient"] == 3

    neg = calculate_modular({"operation": "mod", "a": -17, "n": 5})
    assert neg["result"]["remainder"] == 3
    assert neg["result"]["quotient"] == -4

    pw = calculate_modular({"operation": "pow", "a": 2, "b": 10, "n": 7})
    assert pw["result"]["remainder"] == 2

    add_res = calculate_modular({"operation": "add", "a": 10, "b": 27, "n": 12})
    assert add_res["result"]["remainder"] == 1


def test_modular_validation_errors():
    with pytest.raises(ValidationError):
        calculate_modular({"operation": "mod", "a": 10, "n": 0})
    with pytest.raises(ValidationError):
        calculate_modular({"operation": "mod", "a": 10, "n": -5})


def test_congruence_check():
    yes = check_congruence({"a": 23, "b": 3, "n": 10})
    assert yes["result"]["is_congruent"] is True
    assert yes["result"]["remainder_a"] == 3
    assert yes["result"]["remainder_b"] == 3

    no = check_congruence({"a": 25, "b": 4, "n": 10})
    assert no["result"]["is_congruent"] is False


def test_linear_congruence():
    multi = solve_linear_congruence({"a": 2, "b": 4, "n": 6})
    assert multi["result"]["has_solution"] is True
    assert multi["result"]["solutions"] == [2, 5]

    uniq = solve_linear_congruence({"a": 17, "b": 1, "n": 3120})
    assert uniq["result"]["solutions"] == [2753]

    none = solve_linear_congruence({"a": 4, "b": 3, "n": 6})
    assert none["result"]["has_solution"] is False
    assert none["result"]["solutions"] == []


def test_polynomial_remainder_and_solve():
    rem = solve_polynomial({"mode": "remainder", "coefficients": "1, 0, -2, 5", "a": 3})
    assert rem["result"]["remainder"] == 26
    assert rem["result"]["degree"] == 3

    sol = solve_polynomial({"mode": "solve", "coefficients": "1, 0, -1", "eval_x": 2, "n": 8})
    assert sol["result"]["evaluation"] == 3
    assert sol["result"]["modular_roots"] == [1, 3, 5, 7]


def test_diophantine():
    ok = solve_diophantine({"a": 6, "b": 9, "c": 15, "t_min": -2, "t_max": 2})
    assert ok["result"]["has_solution"] is True
    assert ok["result"]["gcd"] == 3
    for pt in ok["result"]["solutions"]:
        assert 6 * pt["x"] + 9 * pt["y"] == 15

    bad = solve_diophantine({"a": 6, "b": 9, "c": 14})
    assert bad["result"]["has_solution"] is False
