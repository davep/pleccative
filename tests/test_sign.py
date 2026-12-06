"""Tests for the Sign enum and its rotational behaviour."""

##############################################################################
# Python imports.
from typing import Any

##############################################################################
# Pytest imports.
import pytest

##############################################################################
# Local imports.
from pleccative.pleccative import Sign


##############################################################################
def test_sign_members_and_values() -> None:
    """The Sign enum should expose exactly the three 120-degree signs."""
    assert list(Sign) == [Sign.POSITIVE, Sign.NEGATIVE, Sign.PLECCATIVE]
    assert Sign.POSITIVE.value == 0
    assert Sign.NEGATIVE.value == 1
    assert Sign.PLECCATIVE.value == 2
    assert int(Sign.POSITIVE) == 0
    assert int(Sign.NEGATIVE) == 1
    assert int(Sign.PLECCATIVE) == 2


##############################################################################
@pytest.mark.parametrize(
    ("sign", "expected"),
    [
        (Sign.POSITIVE, "+"),
        (Sign.NEGATIVE, "-"),
        (Sign.PLECCATIVE, "|"),
    ],
)
def test_sign_symbol(sign: Sign, expected: str) -> None:
    """Each sign should report its corresponding meme notation symbol."""
    assert sign.symbol == expected


##############################################################################
@pytest.mark.parametrize("sign", list(Sign))
@pytest.mark.parametrize("steps", range(-9, 10))
def test_sign_rotate_modulo_three(sign: Sign, steps: int) -> None:
    """Rotating any sign by an integer number of steps should wrap modulo 3."""
    expected = Sign((int(sign) + steps) % 3)
    result = sign.rotate(steps)
    assert isinstance(result, Sign)
    assert result is expected


##############################################################################
@pytest.mark.parametrize("sign", list(Sign))
def test_sign_rotate_full_cycles_and_inverses(sign: Sign) -> None:
    """Three 120-degree or 240-degree rotations return to the original sign."""
    assert sign.rotate(1).rotate(1).rotate(1) is sign
    assert sign.rotate(2).rotate(2).rotate(2) is sign
    assert sign.rotate(Sign.NEGATIVE).rotate(Sign.PLECCATIVE) is sign
    assert sign.rotate(Sign.PLECCATIVE).rotate(Sign.NEGATIVE) is sign
    assert sign.rotate(Sign.POSITIVE) is sign


##############################################################################
@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (Sign.POSITIVE, Sign.POSITIVE),
        (Sign.NEGATIVE, Sign.NEGATIVE),
        (Sign.PLECCATIVE, Sign.PLECCATIVE),
        ("+", Sign.POSITIVE),
        ("-", Sign.NEGATIVE),
        ("|", Sign.PLECCATIVE),
    ],
)
def test_sign_from_value_valid(raw: Sign | str, expected: Sign) -> None:
    """Sign.from_value should accept both Sign members and symbol strings."""
    assert Sign.from_value(raw) is expected


##############################################################################
@pytest.mark.parametrize(
    "invalid",
    [
        "",
        " ",
        " +",
        "+ ",
        "++",
        "--",
        "||",
        "positive",
        "negative",
        "pleccative",
        "0",
        "/",
        "~",
        0,
        1,
        2,
        None,
    ],
)
def test_sign_from_value_invalid(invalid: Any) -> None:
    """Sign.from_value should raise ValueError for unknown sign inputs."""
    with pytest.raises(ValueError, match="Unknown pleccative sign"):
        Sign.from_value(invalid)


### test_sign.py ends here
