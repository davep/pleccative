"""Tests for unary operators (+, -, ~) and additive operations (+, -, |)."""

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
UNSUPPORTED_OPERANDS: list[Any] = [True, False, "3", None, 1 + 2j, object()]


##############################################################################
class SubPleccative(Pleccative):
    """Subclass used to verify unary operators preserve concrete types."""


##############################################################################
@pytest.mark.parametrize("sign", list(Sign))
@pytest.mark.parametrize("magnitude", [0, 3, 2.5])
def test_unary_pos(magnitude: float, sign: Sign) -> None:
    """Unary + should return an equal copy of the number."""
    value = Pleccative(magnitude, sign)
    result = +value
    assert result == value
    assert result is not value


##############################################################################
@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (Pleccative(0), Pleccative(0)),
        (Pleccative(4, "+"), Pleccative(4, "-")),
        (Pleccative(4, "-"), Pleccative(4, "|")),
        (Pleccative(4, "|"), Pleccative(4, "+")),
        (Pleccative(1.5, "-"), Pleccative(1.5, "|")),
    ],
)
def test_unary_neg(value: Pleccative, expected: Pleccative) -> None:
    """Unary - should rotate the sign by 120 degrees (+ -> - -> | -> +)."""
    assert -value == expected


##############################################################################
@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (Pleccative(0), Pleccative(0)),
        (Pleccative(4, "+"), Pleccative(4, "|")),
        (Pleccative(4, "|"), Pleccative(4, "-")),
        (Pleccative(4, "-"), Pleccative(4, "+")),
        (Pleccative(1.5, "|"), Pleccative(1.5, "-")),
    ],
)
def test_unary_invert(value: Pleccative, expected: Pleccative) -> None:
    """Unary ~ should rotate the sign by 240 degrees (+ -> | -> - -> +)."""
    assert ~value == expected


##############################################################################
@pytest.mark.parametrize("sign", list(Sign))
@pytest.mark.parametrize("magnitude", [0, 5, 3.25])
def test_unary_cycle_identities(magnitude: float, sign: Sign) -> None:
    """Unary - and ~ should form inverse order-3 sign rotations."""
    value = Pleccative(magnitude, sign)
    once_neg = -value
    twice_neg = -once_neg
    thrice_neg = -twice_neg

    assert thrice_neg == value
    assert ~(~(~value)) == value
    assert twice_neg == ~value
    assert ~(~value) == once_neg
    assert -(~value) == value
    assert ~once_neg == value


##############################################################################
def test_unary_preserves_subclass() -> None:
    """Unary operators should return instances of the receiver's subclass."""
    sub = SubPleccative(3, Sign.NEGATIVE)
    assert type(+sub) is SubPleccative
    assert type(-sub) is SubPleccative
    assert type(~sub) is SubPleccative

    sub_zero = SubPleccative(0)
    assert type(+sub_zero) is SubPleccative
    assert type(-sub_zero) is SubPleccative
    assert type(~sub_zero) is SubPleccative


##############################################################################
@pytest.mark.parametrize("sign", list(Sign))
def test_addition_zero_identity(sign: Sign) -> None:
    """Adding zero on either side should return an equal copy."""
    value = Pleccative(7, sign)
    zero = Pleccative(0)

    left_sum = zero + value
    right_sum = value + zero
    assert left_sum == value
    assert right_sum == value
    assert left_sum is not value
    assert right_sum is not value
    assert zero + zero == zero


##############################################################################
@pytest.mark.parametrize("sign", list(Sign))
def test_addition_same_sign(sign: Sign) -> None:
    """Adding numbers with the same sign should add their magnitudes."""
    assert Pleccative(3, sign) + Pleccative(4, sign) == Pleccative(7, sign)
    assert Pleccative(1.5, sign) + Pleccative(2.25, sign) == Pleccative(3.75, sign)


##############################################################################
@pytest.mark.parametrize("sign_a", list(Sign))
@pytest.mark.parametrize("sign_b", list(Sign))
def test_addition_different_signs_equal_magnitude_cancels(
    sign_a: Sign, sign_b: Sign
) -> None:
    """Equal magnitudes with any two distinct signs should cancel to zero."""
    if sign_a is sign_b:
        return
    result = Pleccative(5, sign_a) + Pleccative(5, sign_b)
    assert result == Pleccative(0)
    assert result.sign is Sign.POSITIVE


##############################################################################
@pytest.mark.parametrize("sign_a", list(Sign))
@pytest.mark.parametrize("sign_b", list(Sign))
def test_addition_different_signs_unequal_magnitude(sign_a: Sign, sign_b: Sign) -> None:
    """Unequal magnitudes with distinct signs should keep the larger sign and subtract."""
    if sign_a is sign_b:
        return
    assert Pleccative(8, sign_a) + Pleccative(3, sign_b) == Pleccative(5, sign_a)
    assert Pleccative(3, sign_a) + Pleccative(8, sign_b) == Pleccative(5, sign_b)
    assert Pleccative(5.5, sign_a) + Pleccative(2.25, sign_b) == Pleccative(
        3.25, sign_a
    )


##############################################################################
@pytest.mark.parametrize(
    ("plec", "real", "expected"),
    [
        (Pleccative(5, "+"), 3, Pleccative(8, "+")),
        (Pleccative(5, "+"), -3, Pleccative(2, "+")),
        (Pleccative(2, "+"), -5, Pleccative(3, "-")),
        (Pleccative(5, "-"), 3, Pleccative(2, "-")),
        (Pleccative(5, "-"), -3, Pleccative(8, "-")),
        (Pleccative(5, "|"), 2, Pleccative(3, "|")),
        (Pleccative(5, "|"), -2, Pleccative(3, "|")),
        (Pleccative(2, "|"), 5, Pleccative(3, "+")),
        (Pleccative(2, "|"), -5, Pleccative(3, "-")),
        (Pleccative(5, "|"), 5, Pleccative(0)),
        (Pleccative(5, "|"), -5, Pleccative(0)),
        (Pleccative(4, "|"), 0, Pleccative(4, "|")),
        (Pleccative(4, "|"), 1.5, Pleccative(2.5, "|")),
    ],
)
def test_addition_with_reals(
    plec: Pleccative, real: int | float, expected: Pleccative
) -> None:
    """Addition should interoperate symmetrically with ints and floats."""
    assert plec + real == expected
    assert real + plec == expected


##############################################################################
@pytest.mark.parametrize(
    ("left", "right", "expected"),
    [
        # Standard-looking cases
        (Pleccative(5, "+"), Pleccative(2, "+"), Pleccative(3, "+")),
        (Pleccative(2, "+"), Pleccative(5, "+"), Pleccative(3, "-")),
        (Pleccative(5, "-"), Pleccative(2, "+"), Pleccative(7, "-")),
        (Pleccative(5, "-"), Pleccative(2, "-"), Pleccative(3, "-")),
        # Distinctly pleccative cases (since -(-b) = |b and -(|b) = +b)
        (Pleccative(5, "+"), Pleccative(2, "-"), Pleccative(3, "+")),
        (Pleccative(2, "+"), Pleccative(5, "-"), Pleccative(3, "|")),
        (Pleccative(5, "+"), Pleccative(2, "|"), Pleccative(7, "+")),
        (Pleccative(2, "-"), Pleccative(5, "-"), Pleccative(3, "|")),
        (Pleccative(5, "|"), Pleccative(2, "|"), Pleccative(3, "|")),
        (Pleccative(2, "|"), Pleccative(5, "|"), Pleccative(3, "+")),
        (Pleccative(5, "|"), Pleccative(2, "-"), Pleccative(7, "|")),
        (Pleccative(5, "|"), Pleccative(2, "+"), Pleccative(3, "|")),
    ],
)
def test_subtraction_concrete_rules(
    left: Pleccative, right: Pleccative, expected: Pleccative
) -> None:
    """Subtraction should follow a - b == a + (-b) under 120-degree sign rotation."""
    assert left - right == expected
    assert left - right == left + (-right)


##############################################################################
@pytest.mark.parametrize("sign_a", list(Sign))
@pytest.mark.parametrize("sign_b", list(Sign))
@pytest.mark.parametrize(("mag_a", "mag_b"), [(0, 4), (4, 0), (5, 5), (7, 2), (2, 7)])
def test_subtraction_exhaustive_definition(
    sign_a: Sign, sign_b: Sign, mag_a: float, mag_b: float
) -> None:
    """a - b must always equal a + (-b), and a - a must always equal 0."""
    a = Pleccative(mag_a, sign_a)
    b = Pleccative(mag_b, sign_b)
    assert a - b == a + (-b)
    assert a - a == Pleccative(0)
    assert a - Pleccative(0) == a
    assert Pleccative(0) - a == -a


##############################################################################
@pytest.mark.parametrize(
    ("plec", "real", "left_expected", "right_expected"),
    [
        # plec - real  vs  real - plec
        (Pleccative(5, "|"), 2, Pleccative(3, "|"), Pleccative(7, "+")),
        (Pleccative(5, "|"), -2, Pleccative(7, "|"), Pleccative(3, "+")),
        (Pleccative(2, "-"), 5, Pleccative(7, "-"), Pleccative(3, "+")),
        (Pleccative(5, "-"), 2, Pleccative(7, "-"), Pleccative(3, "|")),
        (Pleccative(3, "+"), 0, Pleccative(3, "+"), Pleccative(3, "-")),
        (Pleccative(3, "|"), 0, Pleccative(3, "|"), Pleccative(3, "+")),
        (Pleccative(4, "|"), 1.5, Pleccative(2.5, "|"), Pleccative(5.5, "+")),
    ],
)
def test_subtraction_with_reals(
    plec: Pleccative,
    real: int | float,
    left_expected: Pleccative,
    right_expected: Pleccative,
) -> None:
    """Both plec - real and real - plec should respect operand order."""
    assert plec - real == left_expected
    assert real - plec == right_expected


##############################################################################
@pytest.mark.parametrize(
    ("left", "right", "expected"),
    [
        # a | b == a + (~b), where ~(+b) = |b, ~(-b) = +b, ~(|b) = -b
        (Pleccative(5, "+"), Pleccative(2, "+"), Pleccative(3, "+")),
        (Pleccative(2, "+"), Pleccative(5, "+"), Pleccative(3, "|")),
        (Pleccative(5, "+"), Pleccative(2, "-"), Pleccative(7, "+")),
        (Pleccative(5, "+"), Pleccative(2, "|"), Pleccative(3, "+")),
        (Pleccative(2, "+"), Pleccative(5, "|"), Pleccative(3, "-")),
        (Pleccative(5, "-"), Pleccative(2, "+"), Pleccative(3, "-")),
        (Pleccative(5, "-"), Pleccative(2, "-"), Pleccative(3, "-")),
        (Pleccative(5, "-"), Pleccative(2, "|"), Pleccative(7, "-")),
        (Pleccative(5, "|"), Pleccative(2, "+"), Pleccative(7, "|")),
        (Pleccative(5, "|"), Pleccative(2, "-"), Pleccative(3, "|")),
        (Pleccative(5, "|"), Pleccative(2, "|"), Pleccative(3, "|")),
        (Pleccative(2, "|"), Pleccative(5, "|"), Pleccative(3, "-")),
    ],
)
def test_binary_or_concrete_rules(
    left: Pleccative, right: Pleccative, expected: Pleccative
) -> None:
    """Binary | should follow a | b == a + (~b) under 240-degree sign rotation."""
    assert (left | right) == expected
    assert (left | right) == left + (~right)


##############################################################################
@pytest.mark.parametrize("sign_a", list(Sign))
@pytest.mark.parametrize("sign_b", list(Sign))
@pytest.mark.parametrize(("mag_a", "mag_b"), [(0, 4), (4, 0), (5, 5), (7, 2), (2, 7)])
def test_binary_or_exhaustive_definition(
    sign_a: Sign, sign_b: Sign, mag_a: float, mag_b: float
) -> None:
    """a | b must always equal a + (~b), and a | a must always equal 0."""
    a = Pleccative(mag_a, sign_a)
    b = Pleccative(mag_b, sign_b)
    assert (a | b) == a + (~b)
    assert (a | a) == Pleccative(0)
    assert (a | Pleccative(0)) == a
    assert (Pleccative(0) | a) == ~a


##############################################################################
@pytest.mark.parametrize(
    ("plec", "real", "left_expected", "right_expected"),
    [
        # plec | real  vs  real | plec
        (Pleccative(5, "-"), 2, Pleccative(3, "-"), Pleccative(7, "+")),
        (Pleccative(2, "-"), 5, Pleccative(3, "|"), Pleccative(7, "+")),
        (Pleccative(5, "|"), 2, Pleccative(7, "|"), Pleccative(3, "-")),
        (Pleccative(5, "|"), -2, Pleccative(3, "|"), Pleccative(7, "-")),
        (Pleccative(3, "+"), 0, Pleccative(3, "+"), Pleccative(3, "|")),
        (Pleccative(3, "-"), 0, Pleccative(3, "-"), Pleccative(3, "+")),
        (Pleccative(4, "+"), 1.5, Pleccative(2.5, "+"), Pleccative(2.5, "|")),
    ],
)
def test_binary_or_with_reals(
    plec: Pleccative,
    real: int | float,
    left_expected: Pleccative,
    right_expected: Pleccative,
) -> None:
    """Both plec | real and real | plec should respect operand order."""
    assert (plec | real) == left_expected
    assert (real | plec) == right_expected


##############################################################################
@pytest.mark.parametrize("invalid", UNSUPPORTED_OPERANDS)
def test_additive_unsupported_operands_raise_type_error(invalid: Any) -> None:
    """Unsupported operand types for +, -, and | should raise TypeError."""
    value = Pleccative(3, Sign.PLECCATIVE)

    with pytest.raises(TypeError):
        _ = value + invalid
    with pytest.raises(TypeError):
        _ = invalid + value

    with pytest.raises(TypeError):
        _ = value - invalid
    with pytest.raises(TypeError):
        _ = invalid - value

    with pytest.raises(TypeError):
        _ = value | invalid
    with pytest.raises(TypeError):
        _ = invalid | value


### test_unary_and_additive.py ends here
