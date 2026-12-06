"""Tests for multiplicative operations (*, /, and **)."""

##############################################################################
# Python imports.
from typing import Any

##############################################################################
# Pytest imports.
import pytest

##############################################################################
# Local imports.
from pleccative import Pleccative
from pleccative.pleccative import Sign

##############################################################################
UNSUPPORTED_OPERANDS: list[Any] = [True, False, "2", None, 1 + 2j, object()]


##############################################################################
@pytest.mark.parametrize(
    ("left_sign", "right_sign", "expected_sign"),
    [
        (Sign.POSITIVE, Sign.POSITIVE, Sign.POSITIVE),
        (Sign.POSITIVE, Sign.NEGATIVE, Sign.NEGATIVE),
        (Sign.POSITIVE, Sign.PLECCATIVE, Sign.PLECCATIVE),
        (Sign.NEGATIVE, Sign.POSITIVE, Sign.NEGATIVE),
        # The signature pleccative rule: negative * negative == pleccative
        (Sign.NEGATIVE, Sign.NEGATIVE, Sign.PLECCATIVE),
        (Sign.NEGATIVE, Sign.PLECCATIVE, Sign.POSITIVE),
        (Sign.PLECCATIVE, Sign.POSITIVE, Sign.PLECCATIVE),
        (Sign.PLECCATIVE, Sign.NEGATIVE, Sign.POSITIVE),
        (Sign.PLECCATIVE, Sign.PLECCATIVE, Sign.NEGATIVE),
    ],
)
def test_multiplication_sign_table(
    left_sign: Sign, right_sign: Sign, expected_sign: Sign
) -> None:
    """Multiplication should scale magnitudes and add signs modulo 3."""
    assert Pleccative(3, left_sign) * Pleccative(4, right_sign) == Pleccative(
        12, expected_sign
    )
    assert Pleccative(2.5, left_sign) * Pleccative(2.0, right_sign) == Pleccative(
        5.0, expected_sign
    )


##############################################################################
@pytest.mark.parametrize("sign", list(Sign))
def test_multiplication_with_zero(sign: Sign) -> None:
    """Multiplying by zero should always produce canonical positive zero."""
    value = Pleccative(7, sign)
    zero = Pleccative(0)

    for product in (value * zero, zero * value, value * 0, 0 * value, zero * zero):
        assert product == zero
        assert product.sign is Sign.POSITIVE


##############################################################################
@pytest.mark.parametrize(
    ("plec", "real", "expected"),
    [
        (Pleccative(3, "+"), 4, Pleccative(12, "+")),
        (Pleccative(3, "+"), -4, Pleccative(12, "-")),
        (Pleccative(3, "-"), 4, Pleccative(12, "-")),
        (Pleccative(3, "-"), -4, Pleccative(12, "|")),
        (Pleccative(3, "|"), 4, Pleccative(12, "|")),
        (Pleccative(3, "|"), -4, Pleccative(12, "+")),
        (Pleccative(4, "|"), -0.5, Pleccative(2, "+")),
        (Pleccative(4, "-"), 1, Pleccative(4, "-")),
    ],
)
def test_multiplication_with_reals(
    plec: Pleccative, real: int | float, expected: Pleccative
) -> None:
    """Multiplication should interoperate symmetrically with ints and floats."""
    assert plec * real == expected
    assert real * plec == expected


##############################################################################
@pytest.mark.parametrize(
    ("left_sign", "right_sign", "expected_sign"),
    [
        (Sign.POSITIVE, Sign.POSITIVE, Sign.POSITIVE),
        (Sign.POSITIVE, Sign.NEGATIVE, Sign.PLECCATIVE),
        (Sign.POSITIVE, Sign.PLECCATIVE, Sign.NEGATIVE),
        (Sign.NEGATIVE, Sign.POSITIVE, Sign.NEGATIVE),
        (Sign.NEGATIVE, Sign.NEGATIVE, Sign.POSITIVE),
        (Sign.NEGATIVE, Sign.PLECCATIVE, Sign.PLECCATIVE),
        (Sign.PLECCATIVE, Sign.POSITIVE, Sign.PLECCATIVE),
        (Sign.PLECCATIVE, Sign.NEGATIVE, Sign.NEGATIVE),
        (Sign.PLECCATIVE, Sign.PLECCATIVE, Sign.POSITIVE),
    ],
)
def test_division_sign_table_and_inverse_of_multiplication(
    left_sign: Sign, right_sign: Sign, expected_sign: Sign
) -> None:
    """Division should divide magnitudes and subtract signs modulo 3."""
    a = Pleccative(12, left_sign)
    b = Pleccative(4, right_sign)
    quotient = a / b

    assert quotient == Pleccative(3, expected_sign)
    assert quotient * b == a
    assert (a * b) / b == a


##############################################################################
@pytest.mark.parametrize("sign", list(Sign))
def test_division_identity_and_zero_numerator(sign: Sign) -> None:
    """Dividing a non-zero number by itself gives +1; zero divided by non-zero gives 0."""
    value = Pleccative(6, sign)
    assert value / value == Pleccative(1, Sign.POSITIVE)
    assert value / 1 == value

    zero_quotient = Pleccative(0) / value
    assert zero_quotient == Pleccative(0)
    assert zero_quotient.sign is Sign.POSITIVE

    assert 0 / value == Pleccative(0)


##############################################################################
@pytest.mark.parametrize("sign", list(Sign))
def test_division_by_zero_raises(sign: Sign) -> None:
    """Dividing any pleccative or real number by zero should raise ZeroDivisionError."""
    value = Pleccative(5, sign)
    zero = Pleccative(0)

    with pytest.raises(ZeroDivisionError):
        _ = value / zero
    with pytest.raises(ZeroDivisionError):
        _ = value / 0
    with pytest.raises(ZeroDivisionError):
        _ = value / 0.0
    with pytest.raises(ZeroDivisionError):
        _ = 5 / zero
    with pytest.raises(ZeroDivisionError):
        _ = 0 / zero


##############################################################################
@pytest.mark.parametrize(
    ("plec", "real", "left_expected", "right_expected"),
    [
        # plec / real  vs  real / plec
        (Pleccative(4, "+"), 2, Pleccative(2, "+"), Pleccative(0.5, "+")),
        (Pleccative(4, "+"), -2, Pleccative(2, "|"), Pleccative(0.5, "-")),
        (Pleccative(4, "-"), 2, Pleccative(2, "-"), Pleccative(0.5, "|")),
        (Pleccative(4, "-"), -2, Pleccative(2, "+"), Pleccative(0.5, "+")),
        (Pleccative(4, "|"), 2, Pleccative(2, "|"), Pleccative(0.5, "-")),
        (Pleccative(4, "|"), -2, Pleccative(2, "-"), Pleccative(0.5, "|")),
        (Pleccative(2, "|"), 0.5, Pleccative(4, "|"), Pleccative(0.25, "-")),
    ],
)
def test_division_with_reals(
    plec: Pleccative,
    real: int | float,
    left_expected: Pleccative,
    right_expected: Pleccative,
) -> None:
    """Both plec / real and real / plec should respect operand order."""
    assert plec / real == left_expected
    assert real / plec == right_expected


##############################################################################
@pytest.mark.parametrize("sign", list(Sign))
@pytest.mark.parametrize("magnitude", [0, 1, 5, 2.5])
def test_pow_zero_exponent(magnitude: float, sign: Sign) -> None:
    """Any pleccative number (including 0) raised to 0 should equal +1."""
    assert Pleccative(magnitude, sign) ** 0 == Pleccative(1, Sign.POSITIVE)


##############################################################################
@pytest.mark.parametrize("exponent", [1, 2, 3, 7])
def test_pow_zero_base_positive_exponent(exponent: int) -> None:
    """Zero raised to any positive integer power should remain canonical zero."""
    result = Pleccative(0) ** exponent
    assert result == Pleccative(0)
    assert result.sign is Sign.POSITIVE


##############################################################################
@pytest.mark.parametrize("exponent", [-1, -2, -3, -10])
def test_pow_zero_base_negative_exponent_raises(exponent: int) -> None:
    """Zero raised to any negative integer power should raise ZeroDivisionError."""
    with pytest.raises(ZeroDivisionError):
        _ = Pleccative(0) ** exponent


##############################################################################
@pytest.mark.parametrize(
    ("base", "exponent", "expected"),
    [
        # Positive base always stays positive
        (Pleccative(2, "+"), 1, Pleccative(2, "+")),
        (Pleccative(2, "+"), 2, Pleccative(4, "+")),
        (Pleccative(2, "+"), 3, Pleccative(8, "+")),
        (Pleccative(2, "+"), -1, Pleccative(0.5, "+")),
        (Pleccative(2, "+"), -2, Pleccative(0.25, "+")),
        # Negative base cycles -, |, + (period 3)
        (Pleccative(2, "-"), 1, Pleccative(2, "-")),
        (Pleccative(2, "-"), 2, Pleccative(4, "|")),
        (Pleccative(2, "-"), 3, Pleccative(8, "+")),
        (Pleccative(2, "-"), 4, Pleccative(16, "-")),
        (Pleccative(2, "-"), 5, Pleccative(32, "|")),
        (Pleccative(2, "-"), 6, Pleccative(64, "+")),
        (Pleccative(2, "-"), -1, Pleccative(0.5, "|")),
        (Pleccative(2, "-"), -2, Pleccative(0.25, "-")),
        (Pleccative(2, "-"), -3, Pleccative(0.125, "+")),
        # Pleccative base cycles |, -, + (period 3)
        (Pleccative(2, "|"), 1, Pleccative(2, "|")),
        (Pleccative(2, "|"), 2, Pleccative(4, "-")),
        (Pleccative(2, "|"), 3, Pleccative(8, "+")),
        (Pleccative(2, "|"), 4, Pleccative(16, "|")),
        (Pleccative(2, "|"), 5, Pleccative(32, "-")),
        (Pleccative(2, "|"), 6, Pleccative(64, "+")),
        (Pleccative(2, "|"), -1, Pleccative(0.5, "-")),
        (Pleccative(2, "|"), -2, Pleccative(0.25, "|")),
        (Pleccative(2, "|"), -3, Pleccative(0.125, "+")),
    ],
)
def test_pow_integer_exponents(
    base: Pleccative, exponent: int, expected: Pleccative
) -> None:
    """Exponentiation should raise magnitude and multiply sign modulo 3."""
    assert base**exponent == expected


##############################################################################
@pytest.mark.parametrize("invalid", UNSUPPORTED_OPERANDS)
def test_mul_and_div_unsupported_operands_raise_type_error(invalid: Any) -> None:
    """Unsupported operand types for * and / should raise TypeError."""
    value = Pleccative(4, Sign.NEGATIVE)

    with pytest.raises(TypeError):
        _ = value * invalid
    with pytest.raises(TypeError):
        _ = invalid * value

    with pytest.raises(TypeError):
        _ = value / invalid
    with pytest.raises(TypeError):
        _ = invalid / value


##############################################################################
@pytest.mark.parametrize(
    "invalid_exponent",
    [0.5, 2.0, True, False, Pleccative(2, "+"), "2", None, 1 + 1j],
)
def test_pow_unsupported_exponents_raise_type_error(invalid_exponent: Any) -> None:
    """Only non-bool int exponents should be supported by __pow__."""
    value = Pleccative(2, Sign.PLECCATIVE)
    with pytest.raises(TypeError):
        _ = value**invalid_exponent


##############################################################################
def test_rpow_not_supported() -> None:
    """Raising a real number to a Pleccative exponent should raise TypeError."""
    exponent: Any = Pleccative(2, Sign.POSITIVE)
    with pytest.raises(TypeError):
        _ = 2**exponent


### test_multiplicative.py ends here
