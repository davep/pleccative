"""Tests for Pleccative construction, representation, equality, and hashing."""

##############################################################################
# Python imports.
import math
import operator
from collections.abc import Callable
from typing import Any

##############################################################################
# Pytest imports.
import pytest

##############################################################################
# Local imports.
from pleccative import Pleccative, Sign


##############################################################################
def test_default_construction() -> None:
    """Default construction should produce canonical positive zero."""
    zero = Pleccative()
    assert zero.magnitude == 0.0
    assert isinstance(zero.magnitude, float)
    assert zero.sign is Sign.POSITIVE


##############################################################################
@pytest.mark.parametrize("magnitude", [1, 2.5, 100, 1e-9])
@pytest.mark.parametrize(
    ("raw_sign", "expected_sign"),
    [
        (Sign.POSITIVE, Sign.POSITIVE),
        (Sign.NEGATIVE, Sign.NEGATIVE),
        (Sign.PLECCATIVE, Sign.PLECCATIVE),
        ("+", Sign.POSITIVE),
        ("-", Sign.NEGATIVE),
        ("|", Sign.PLECCATIVE),
    ],
)
def test_construction_valid(
    magnitude: float, raw_sign: Sign | str, expected_sign: Sign
) -> None:
    """Pleccative should store float magnitude and resolved Sign."""
    value = Pleccative(magnitude, raw_sign)
    assert value.magnitude == float(magnitude)
    assert isinstance(value.magnitude, float)
    assert value.sign is expected_sign


##############################################################################
@pytest.mark.parametrize(
    "raw_sign",
    [Sign.POSITIVE, Sign.NEGATIVE, Sign.PLECCATIVE, "+", "-", "|"],
)
@pytest.mark.parametrize("zero_mag", [0, 0.0])
def test_zero_canonicalisation(zero_mag: float, raw_sign: Sign | str) -> None:
    """Any zero-magnitude pleccative number should canonicalise to positive zero."""
    zero = Pleccative(zero_mag, raw_sign)
    assert zero.magnitude == 0.0
    assert zero.sign is Sign.POSITIVE
    assert zero == Pleccative(0)


##############################################################################
@pytest.mark.parametrize("negative_value", [-1, -0.0001, -3, -42.5, -1e10])
def test_single_arg_negative_real_construction(negative_value: float) -> None:
    """Single-argument Pleccative(-x) should produce a negative Pleccative."""
    value = Pleccative(negative_value)
    assert value.magnitude == float(abs(negative_value))
    assert isinstance(value.magnitude, float)
    assert value.sign is Sign.NEGATIVE
    assert value == Pleccative(abs(negative_value), "-")
    assert value == Pleccative(str(negative_value))
    assert value == negative_value


##############################################################################
def test_negative_zero_canonicalisation() -> None:
    """Negative zero should canonicalise to positive zero with +0.0 magnitude."""
    zero = Pleccative(-0.0)
    assert zero.magnitude == 0.0
    assert math.copysign(1.0, zero.magnitude) == 1.0
    assert zero.sign is Sign.POSITIVE
    assert zero == Pleccative(0)


##############################################################################
@pytest.mark.parametrize("negative_mag", [-1, -0.0001, -42.5, -1e10])
@pytest.mark.parametrize(
    "sign", [Sign.POSITIVE, Sign.NEGATIVE, Sign.PLECCATIVE, "+", "-", "|"]
)
def test_negative_magnitude_rejected_with_explicit_sign(
    negative_mag: float, sign: Sign | str
) -> None:
    """Passing a negative magnitude alongside an explicit sign should raise ValueError."""
    with pytest.raises(
        ValueError,
        match="Magnitude must be non-negative when a sign is explicitly provided",
    ):
        Pleccative(negative_mag, sign)


##############################################################################
@pytest.mark.parametrize("bad_sign", ["", "x", "++", "positive"])
def test_invalid_sign_rejected_for_nonzero(bad_sign: str) -> None:
    """Invalid signs should raise ValueError for non-zero magnitudes."""
    with pytest.raises(ValueError, match="Unknown pleccative sign"):
        Pleccative(5, bad_sign)


##############################################################################
def test_invalid_sign_rejected_for_zero() -> None:
    """Invalid signs should also raise ValueError when magnitude is zero."""
    with pytest.raises(ValueError, match="Unknown pleccative sign"):
        Pleccative(0, "invalid")


##############################################################################
def test_none_sign_rejected() -> None:
    """Explicitly passing None as sign should raise ValueError, not default to POSITIVE."""
    bad_sign: Any = None
    with pytest.raises(ValueError, match="Unknown pleccative sign"):
        Pleccative(5, bad_sign)


##############################################################################
def test_keyword_argument_construction() -> None:
    """Keyword arguments should work for numeric construction."""
    assert Pleccative(magnitude=5, sign="|") == Pleccative(5, Sign.PLECCATIVE)
    assert Pleccative(magnitude=2.5, sign=Sign.NEGATIVE) == Pleccative(
        2.5, Sign.NEGATIVE
    )
    assert Pleccative(sign="-") == Pleccative(0)


##############################################################################
@pytest.mark.parametrize(
    ("literal", "expected_magnitude", "expected_sign"),
    [
        # Implicit positive
        ("5", 5.0, Sign.POSITIVE),
        ("2.5", 2.5, Sign.POSITIVE),
        (".5", 0.5, Sign.POSITIVE),
        ("5.", 5.0, Sign.POSITIVE),
        ("1e3", 1000.0, Sign.POSITIVE),
        ("1.5e-2", 0.015, Sign.POSITIVE),
        ("1_000.5", 1000.5, Sign.POSITIVE),
        # Explicit positive
        ("+5", 5.0, Sign.POSITIVE),
        ("+2.5", 2.5, Sign.POSITIVE),
        ("+.5", 0.5, Sign.POSITIVE),
        ("+5.", 5.0, Sign.POSITIVE),
        ("+1e3", 1000.0, Sign.POSITIVE),
        ("+1_000", 1000.0, Sign.POSITIVE),
        # Negative
        ("-5", 5.0, Sign.NEGATIVE),
        ("-2.5", 2.5, Sign.NEGATIVE),
        ("-.5", 0.5, Sign.NEGATIVE),
        ("-5.", 5.0, Sign.NEGATIVE),
        ("-1e3", 1000.0, Sign.NEGATIVE),
        ("-1_000", 1000.0, Sign.NEGATIVE),
        # Pleccative
        ("|5", 5.0, Sign.PLECCATIVE),
        ("|2.5", 2.5, Sign.PLECCATIVE),
        ("|.5", 0.5, Sign.PLECCATIVE),
        ("|5.", 5.0, Sign.PLECCATIVE),
        ("|1e3", 1000.0, Sign.PLECCATIVE),
        ("|1.5e-2", 0.015, Sign.PLECCATIVE),
        ("|1_000.5", 1000.5, Sign.PLECCATIVE),
        # Surrounding whitespace
        ("  |5  ", 5.0, Sign.PLECCATIVE),
        ("\t-2.5\n", 2.5, Sign.NEGATIVE),
        ("  +3  ", 3.0, Sign.POSITIVE),
        ("  4  ", 4.0, Sign.POSITIVE),
        # Zero canonicalisation
        ("0", 0.0, Sign.POSITIVE),
        ("0.0", 0.0, Sign.POSITIVE),
        ("+0", 0.0, Sign.POSITIVE),
        ("-0", 0.0, Sign.POSITIVE),
        ("|0", 0.0, Sign.POSITIVE),
        ("-0.0", 0.0, Sign.POSITIVE),
        ("|0.0", 0.0, Sign.POSITIVE),
        ("  |0  ", 0.0, Sign.POSITIVE),
    ],
)
def test_construction_from_string_valid(
    literal: str, expected_magnitude: float, expected_sign: Sign
) -> None:
    """Pleccative(str) should parse valid signed and unsigned numeric literals."""
    value = Pleccative(literal)
    assert value.magnitude == expected_magnitude
    assert isinstance(value.magnitude, float)
    assert value.sign is expected_sign


##############################################################################
@pytest.mark.parametrize(
    "value",
    [
        Pleccative(0),
        Pleccative(5, "+"),
        Pleccative(5, "-"),
        Pleccative(5, "|"),
        Pleccative(2.5, "+"),
        Pleccative(2.5, "-"),
        Pleccative(2.5, "|"),
    ],
)
def test_construction_from_string_roundtrips_str_and_repr(value: Pleccative) -> None:
    """Pleccative(str(x)) and Pleccative(repr(x)) should reproduce x."""
    assert Pleccative(str(value)) == value
    assert Pleccative(repr(value)) == value


##############################################################################
@pytest.mark.parametrize(
    "bad_literal",
    [
        "",
        "   ",
        "\t\n",
        "+",
        "-",
        "|",
        "  |  ",
        "+ 5",
        "- 5",
        "| 5",
        "|\t5",
        "++5",
        "--5",
        "||5",
        "+-5",
        "-+5",
        "|+5",
        "|-5",
        "+|5",
        "-|5",
        "5+",
        "5-",
        "5|",
        "abc",
        "|abc",
        "1+2j",
        "|1+2",
        "|5 6",
        "5 6",
    ],
)
def test_construction_from_string_invalid(bad_literal: str) -> None:
    """Malformed string literals should raise ValueError."""
    with pytest.raises(ValueError, match="Invalid pleccative literal"):
        Pleccative(bad_literal)


##############################################################################
@pytest.mark.parametrize(
    "second_arg", [Sign.POSITIVE, Sign.NEGATIVE, "+", "-", "|", None]
)
def test_construction_from_string_rejects_second_argument(second_arg: Any) -> None:
    """Like complex(), passing a second arg with a string should raise TypeError."""
    first: Any = "|5"
    with pytest.raises(TypeError, match="can't take second arg if first is a string"):
        Pleccative(first, second_arg)
    with pytest.raises(TypeError, match="can't take second arg if first is a string"):
        Pleccative(first, sign=second_arg)


##############################################################################
def test_construction_from_union_type() -> None:
    """A float | str union should be accepted cleanly by static typing and at runtime."""
    inputs: list[float | str] = [3, -2.5, "|4", "-1.5"]
    results = [Pleccative(item) for item in inputs]
    assert results == [
        Pleccative(3, "+"),
        Pleccative(2.5, "-"),
        Pleccative(4, "|"),
        Pleccative(1.5, "-"),
    ]


##############################################################################
def test_immutability_and_slots() -> None:
    """magnitude and sign should be read-only and arbitrary attributes disallowed."""
    value = Pleccative(3, Sign.PLECCATIVE)
    with pytest.raises(AttributeError):
        value.magnitude = 4.0  # type: ignore[misc]
    with pytest.raises(AttributeError):
        value.sign = Sign.POSITIVE  # type: ignore[misc]
    with pytest.raises(AttributeError):
        value.extra = 123  # type: ignore[attr-defined]


##############################################################################
@pytest.mark.parametrize("sign", list(Sign))
@pytest.mark.parametrize("magnitude", [0, 1, 3.75, 100])
def test_abs(magnitude: float, sign: Sign) -> None:
    """abs() should return the non-negative float magnitude."""
    result = abs(Pleccative(magnitude, sign))
    assert result == float(magnitude)
    assert isinstance(result, float)


##############################################################################
@pytest.mark.parametrize("sign", list(Sign))
def test_bool(sign: Sign) -> None:
    """Only zero-magnitude numbers should be falsy."""
    assert not bool(Pleccative(0, sign))
    assert bool(Pleccative(1, sign))
    assert bool(Pleccative(1e-12, sign))


##############################################################################
@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (Pleccative(0), "0"),
        (Pleccative(0, "-"), "0"),
        (Pleccative(0, "|"), "0"),
        (Pleccative(0.0, "|"), "0"),
        (Pleccative(5, "+"), "+5"),
        (Pleccative(5.0, "+"), "+5"),
        (Pleccative(5, "-"), "-5"),
        (Pleccative(5.0, "-"), "-5"),
        (Pleccative(5, "|"), "|5"),
        (Pleccative(5.0, "|"), "|5"),
        (Pleccative(2.5, "+"), "+2.5"),
        (Pleccative(2.5, "-"), "-2.5"),
        (Pleccative(2.5, "|"), "|2.5"),
    ],
)
def test_str_and_repr(value: Pleccative, expected: str) -> None:
    """Both str() and repr() should render the three-sign notation cleanly."""
    assert str(value) == expected
    assert repr(value) == expected


##############################################################################
def test_equality_between_pleccatives() -> None:
    """Equality should compare both magnitude and sign."""
    assert Pleccative(3, "+") == Pleccative(3.0, Sign.POSITIVE)
    assert Pleccative(3, "-") == Pleccative(3.0, Sign.NEGATIVE)
    assert Pleccative(3, "|") == Pleccative(3.0, Sign.PLECCATIVE)
    assert Pleccative(0, "+") == Pleccative(0, "-") == Pleccative(0, "|")

    assert Pleccative(3, "+") != Pleccative(3, "-")
    assert Pleccative(3, "+") != Pleccative(3, "|")
    assert Pleccative(3, "-") != Pleccative(3, "|")
    assert Pleccative(3, "|") != Pleccative(4, "|")


##############################################################################
@pytest.mark.parametrize(
    ("plec", "real"),
    [
        (Pleccative(0), 0),
        (Pleccative(0), 0.0),
        (Pleccative(0), -0.0),
        (Pleccative(5, "+"), 5),
        (Pleccative(5, "+"), 5.0),
        (Pleccative(2.5, "+"), 2.5),
        (Pleccative(5, "-"), -5),
        (Pleccative(5, "-"), -5.0),
        (Pleccative(2.5, "-"), -2.5),
    ],
)
def test_equality_with_matching_real_numbers(
    plec: Pleccative, real: int | float
) -> None:
    """Positive, negative, and zero pleccatives should equal matching reals."""
    assert plec == real
    assert real == plec
    assert (plec != real) is False
    assert (real != plec) is False


##############################################################################
@pytest.mark.parametrize(
    ("plec", "other"),
    [
        (Pleccative(5, "|"), 5),
        (Pleccative(5, "|"), -5),
        (Pleccative(5, "|"), 5.0),
        (Pleccative(5, "|"), -5.0),
        (Pleccative(5, "|"), 0),
        (Pleccative(5, "+"), -5),
        (Pleccative(5, "-"), 5),
        (Pleccative(1, "+"), True),
        (Pleccative(0), False),
        (Pleccative(5, "+"), "+5"),
        (Pleccative(5, "+"), None),
        (Pleccative(5, "+"), complex(5, 0)),
        (Pleccative(5, "|"), object()),
    ],
)
def test_inequality_with_non_matching_values(plec: Pleccative, other: Any) -> None:
    """Pleccatives should not compare equal to non-matching reals, bools, or other types."""
    assert plec != other
    assert other != plec
    assert (plec == other) is False
    assert (other == plec) is False


##############################################################################
@pytest.mark.parametrize(
    "op",
    [operator.lt, operator.le, operator.gt, operator.ge],
)
def test_ordering_not_supported(op: Callable[[Any, Any], bool]) -> None:
    """Pleccative numbers have no total order and should raise TypeError."""
    a = Pleccative(2, "+")
    b = Pleccative(3, "|")
    with pytest.raises(TypeError):
        op(a, b)
    with pytest.raises(TypeError):
        op(a, 5)
    with pytest.raises(TypeError):
        op(5, a)


##############################################################################
@pytest.mark.parametrize(
    ("a", "b"),
    [
        (Pleccative(0), Pleccative(0.0)),
        (Pleccative(0, "+"), Pleccative(0, "-")),
        (Pleccative(0, "-"), Pleccative(0, "|")),
        (Pleccative(5, "+"), Pleccative(5.0, Sign.POSITIVE)),
        (Pleccative(5, "-"), Pleccative(5.0, Sign.NEGATIVE)),
        (Pleccative(4, "|"), Pleccative(4.0, Sign.PLECCATIVE)),
    ],
)
def test_hash_equal_pleccatives(a: Pleccative, b: Pleccative) -> None:
    """Equal Pleccative instances should produce identical hashes."""
    assert a == b
    assert hash(a) == hash(b)


##############################################################################
@pytest.mark.parametrize("real", [0, 0.0, -0.0, 1, 5, 5.0, 2.5, -1, -5, -5.0, -2.5])
def test_hash_consistent_with_reals(real: int | float) -> None:
    """A Pleccative equal to a real number should share its hash."""
    plec = Pleccative(real)
    assert plec == real
    assert hash(plec) == hash(real)


##############################################################################
def test_set_deduplication_with_reals() -> None:
    """Sets should deduplicate equal reals and keep distinct signs separate."""
    assert (
        len(
            {
                Pleccative(0),
                0,
                Pleccative(5, "+"),
                5,
                Pleccative(5, "-"),
                -5,
                Pleccative(5, "|"),
            }
        )
        == 4
    )


##############################################################################
@pytest.mark.parametrize(
    ("key", "expected"),
    [
        (Pleccative(5, "+"), "pos"),
        (5, "pos"),
        (5.0, "pos"),
        (Pleccative(5, "-"), "neg"),
        (-5, "neg"),
        (-5.0, "neg"),
        (Pleccative(5, "|"), "plec"),
    ],
)
def test_dict_lookup_by_pleccative_and_real(
    key: Pleccative | int | float, expected: str
) -> None:
    """Dicts keyed by Pleccative should resolve both Pleccative and equal real keys."""
    mapping: dict[Pleccative | int | float, str] = {
        Pleccative(5, "+"): "pos",
        Pleccative(5, "-"): "neg",
        Pleccative(5, "|"): "plec",
    }
    assert mapping[key] == expected


### test_construction_and_representation.py ends here
