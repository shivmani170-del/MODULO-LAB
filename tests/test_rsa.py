"""Automated tests for RSA Key Generation, Encryption, and Decryption."""

import pytest

from mathematics.common import ValidationError
from mathematics.rsa import rsa_decrypt, rsa_encrypt, rsa_generate


def test_rsa_standard_vector():
    keys = rsa_generate({"p": 61, "q": 53, "e": 17})
    assert keys["result"]["n"] == 3233
    assert keys["result"]["phi"] == 3120
    assert keys["result"]["e"] == 17
    assert keys["result"]["d"] == 2753

    enc = rsa_encrypt({"m": 65, "e": 17, "n": 3233})
    assert enc["result"]["ciphertext"] == 2790

    dec = rsa_decrypt({"c": 2790, "d": 2753, "n": 3233, "expected_m": 65})
    assert dec["result"]["recovered_message"] == 65
    assert dec["result"]["verified"] is True


def test_rsa_validation():
    with pytest.raises(ValidationError):
        rsa_generate({"p": 60, "q": 53})  # 60 not prime
    with pytest.raises(ValidationError):
        rsa_generate({"p": 61, "q": 61})  # p == q
    with pytest.raises(ValidationError):
        rsa_encrypt({"m": 4000, "e": 17, "n": 3233})  # M >= n
