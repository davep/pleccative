"""Tests for algebraic laws and distinctive properties of pleccative arithmetic."""

##############################################################################
# Pytest imports.
import pytest

##############################################################################
# Local imports.
from pleccative import Pleccative
from pleccative.pleccative import Sign

##############################################################################
# Dyadic / exact-in-binary-float magnitudes so exact equality holds cleanly.
SAMPLE_MAGNITUDES: tuple[float, ...] = (0.0, 0.5, 1.0, 2.0, 4.0)
NONZERO_MAGNITUDES: tuple[float, ...] = (0.5, 1.0, 2.0, 4.0)

SAMPLE_VALUES: list[Pleccative] = [
    Pleccative(0),
    *(Pleccative(m, s) for m in NONZERO_MAGNITUDES for s in Sign),
]
NONZERO_VALUES: list[Pleccative] = [
    Pleccative(m, s) for m in NONZERO_MAGNITUDES for s in Sign
]


##############################################################################
def test_addition_is_commutative() -> None:
    """a + b == b + a for all pairs of pleccative numbers."""
    for a in SAMPLE_VALUES:
        for b in SAMPLE_VALUES:
            assert a + b == b + a


##############################################################################
def test_addition_is_not_associative() -> None:
    """Pairwise-cancellation pleccative addition is famously non-associative."""
    a = Pleccative(5, "+")
    b = Pleccative(3, "-")
    c = Pleccative(2, "|")

    assert (a + b) + c == Pleccative(0)
    assert a + (b + c) == Pleccative(4, "+")
    assert (a + b) + c != a + (b + c)

    # Also true for equal magnitudes across all three signs:
    x = Pleccative(3, "+")
    y = Pleccative(3, "-")
    z = Pleccative(3, "|")
    assert (x + y) + z == z
    assert x + (y + z) == x
    assert (x + y) + z != x + (y + z)


##############################################################################
@pytest.mark.parametrize("value", NONZERO_VALUES)
def test_every_nonzero_has_two_distinct_additive_inverses(value: Pleccative) -> None:
    """Every non-zero pleccative number cancels to zero with both -value and ~value."""
    neg = -value
    inv = ~value
    assert neg != inv
    assert value + neg == Pleccative(0)
    assert value + inv == Pleccative(0)


##############################################################################
def test_multiplicative_abelian_group_laws() -> None:
    """Non-zero pleccative numbers form an abelian group under multiplication."""
    one = Pleccative(1, Sign.POSITIVE)
    small_nonzero = [Pleccative(m, s) for m in (0.5, 2.0) for s in Sign]

    for a in small_nonzero:
        # Identity
        assert a * one == a
        assert one * a == a

        # Inverse
        reciprocal = one / a
        assert a * reciprocal == one
        assert reciprocal * a == one

        # Unit ray elements have order dividing 3
        unit = Pleccative(1.0, a.sign)
        assert unit**3 == one

        for b in small_nonzero:
            # Commutativity
            assert a * b == b * a
            for c in small_nonzero:
                # Associativity
                assert (a * b) * c == a * (b * c)


##############################################################################
def test_multiplication_distributes_over_additive_operations() -> None:
    """Multiplication scales magnitudes and rotates signs, so it distributes over +, -, and |."""
    subset = [Pleccative(0), *(Pleccative(m, s) for m in (1.0, 2.0) for s in Sign)]

    for c in subset:
        for a in subset:
            for b in subset:
                assert c * (a + b) == (c * a) + (c * b)
                assert c * (a - b) == (c * a) - (c * b)
                assert c * (a | b) == (c * a) | (c * b)


##############################################################################
@pytest.mark.parametrize("sign", list(Sign))
def test_power_laws(sign: Sign) -> None:
    """Integer exponentiation should satisfy the standard multiplicative power laws."""
    x = Pleccative(2.0, sign)
    y = Pleccative(4.0, sign.rotate(1))

    for m in range(-3, 4):
        assert x ** (-m) == 1 / (x**m)
        assert (x * y) ** m == (x**m) * (y**m)
        for n in range(-3, 4):
            assert x ** (m + n) == (x**m) * (x**n)
            assert (x**m) ** n == x ** (m * n)


##############################################################################
@pytest.mark.parametrize("value", SAMPLE_VALUES)
def test_rotational_operator_consistency(value: Pleccative) -> None:
    """Unary - and ~ must agree with multiplication by -1 and |1."""
    neg_one = Pleccative(1, Sign.NEGATIVE)
    plec_one = Pleccative(1, Sign.PLECCATIVE)

    assert -value == neg_one * value == value * neg_one == (-1) * value
    assert ~value == plec_one * value == value * plec_one

    other = Pleccative(2, Sign.PLECCATIVE)
    assert value - other == value + (neg_one * other)
    assert (value | other) == value + (plec_one * other)


### test_algebraic_properties.py ends here
