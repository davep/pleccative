"""Idiomatic numeric implementation of pleccative numbers modelled after complex."""

##############################################################################
# Future imports.
from __future__ import annotations

##############################################################################
# Python imports.
from enum import Enum, IntEnum
from typing import Final, Literal, Self, overload


##############################################################################
class _Unset(Enum):
    """Sentinel type for omitted optional arguments."""

    UNSET = "<UNSET>"
    """A sentinel value indicating that an optional argument was not provided."""


##############################################################################
_UNSET: Final[_Unset] = _Unset.UNSET
"""A sentinel value indicating that an optional argument was not provided."""


##############################################################################
class Sign(IntEnum):
    """Represents the three signs in a pleccative number system."""

    POSITIVE = 0
    """The positive sign."""
    NEGATIVE = 1
    """The negative sign."""
    PLECCATIVE = 2
    """The pleccative sign."""

    @property
    def symbol(self) -> str:
        """The display symbol for the sign."""
        return ("+", "-", "|")[self]

    def rotate(self, steps: int) -> Sign:
        """Rotate this sign by a given number of 120-degree steps modulo 3.

        Args:
            steps: The number of 120-degree steps to rotate the sign.

        Returns:
            The new `Sign` after rotation.
        """
        return Sign((int(self) + steps) % 3)

    @classmethod
    def from_value(cls, value: Sign | str) -> Sign:
        """Resolve a `Sign` enum member or symbol string.

        Args:
            value: A `Sign` enum member or a string representing the sign.

        Returns:
            The corresponding `Sign` enum member.
        """
        if isinstance(value, Sign):
            return value
        mapping: dict[str, Sign] = {
            "+": cls.POSITIVE,
            "-": cls.NEGATIVE,
            "|": cls.PLECCATIVE,
        }
        try:
            return mapping[value]
        except KeyError as error:
            raise ValueError(f"Unknown pleccative sign: {value!r}") from error


##############################################################################
class Pleccative:
    """Represents a pleccative number with an interface modelled on Python's complex."""

    __slots__ = ("_magnitude", "_sign")

    @overload
    def __init__(self, value: str, /) -> None: ...

    @overload
    def __init__(
        self, magnitude: float = 0.0, sign: Sign | str = Sign.POSITIVE
    ) -> None: ...

    def __init__(
        self,
        magnitude: float | str = 0.0,
        sign: Sign | str | Literal[_Unset.UNSET] = _UNSET,
    ) -> None:
        """Initialise a pleccative number from a value, or a magnitude and sign.

        Args:
            magnitude: Either a string representation (such as `"+3"`, `"-2.5"`,
                `"|4"`, `"5"`, or `"0"`), a real number (negative values become
                `Sign.NEGATIVE` when `sign` is omitted), or a non-negative
                magnitude paired with an explicit `sign`.
            sign: The rotational sign, either a `Sign` enum member or a string.
                Must not be supplied when the first argument is a string, and
                requires a non-negative `magnitude`.

        Raises:
            TypeError: If a second argument is supplied when the first argument
                is a string.
            ValueError: If a negative magnitude is paired with an explicit sign,
                the sign is invalid, or the string cannot be parsed as a
                pleccative number.
        """
        self._magnitude: float
        """The non-negative distance from zero."""
        self._sign: Sign
        """The rotational sign of the number."""
        if isinstance(magnitude, str):
            if sign is not _UNSET:
                raise TypeError(
                    "Pleccative() can't take second arg if first is a string"
                )
            parsed_magnitude, resolved_sign = self._parse(magnitude)
            self._magnitude: float = parsed_magnitude
            self._sign: Sign = Sign.POSITIVE if self._magnitude == 0 else resolved_sign
            return

        if sign is _UNSET:
            self._magnitude = abs(float(magnitude))
            self._sign = Sign.NEGATIVE if magnitude < 0 else Sign.POSITIVE
            return

        if magnitude < 0:
            raise ValueError(
                "Magnitude must be non-negative when a sign is explicitly provided."
            )
        resolved_sign = Sign.from_value(sign)
        self._magnitude = abs(float(magnitude))
        self._sign = Sign.POSITIVE if self._magnitude == 0 else resolved_sign

    @staticmethod
    def _parse(value: str) -> tuple[float, Sign]:
        """Parse a string literal into a non-negative magnitude and sign.

        Args:
            value: The string to parse.

        Returns:
            A `(magnitude, sign)` tuple.

        Raises:
            ValueError: If the string is not a valid pleccative literal.
        """
        text = value.strip()
        if not text:
            raise ValueError(f"Invalid pleccative literal: {value!r}")

        if text[0] in ("+", "-", "|"):
            sign = Sign.from_value(text[0])
            number_text = text[1:]
        else:
            sign = Sign.POSITIVE
            number_text = text

        if (
            not number_text
            or number_text[0].isspace()
            or number_text[0] in ("+", "-", "|")
        ):
            raise ValueError(f"Invalid pleccative literal: {value!r}")

        try:
            magnitude = float(number_text)
        except ValueError as error:
            raise ValueError(f"Invalid pleccative literal: {value!r}") from error

        return magnitude, sign

    @property
    def magnitude(self) -> float:
        """The non-negative distance from zero."""
        return self._magnitude

    @property
    def sign(self) -> Sign:
        """The rotational sign of the number."""
        return self._sign

    @classmethod
    def _coerce(cls, value: Pleccative | int | float) -> Self | None:
        """Convert real numbers into Pleccative instances.

        Args:
            value: A `Pleccative` instance or a real number.

        Returns:
            A `Pleccative` instance corresponding to the input value or
            `None` if the input type is unsupported.
        """
        if isinstance(value, cls):
            return value
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return cls(value)
        return None

    def __abs__(self) -> float:
        """Return the magnitude of the number."""
        return self._magnitude

    def __bool__(self) -> bool:
        """Return True when the magnitude is non-zero."""
        return self._magnitude != 0.0

    def __eq__(self, other: object) -> bool:
        """Compare equality with another Pleccative or real number."""
        if isinstance(other, Pleccative):
            return self._magnitude == other._magnitude and self._sign == other._sign
        if (
            isinstance(other, (int, float))
            and not isinstance(other, bool)
            and ((coerced := self._coerce(other)) is not None)
        ):
            return self._magnitude == coerced._magnitude and self._sign == coerced._sign
        return NotImplemented

    def __hash__(self) -> int:
        """Hash consistently with real numbers when sign is POSITIVE, NEGATIVE, or zero."""
        if self._magnitude == 0.0:
            return hash(0.0)
        if self._sign == Sign.POSITIVE:
            return hash(self._magnitude)
        if self._sign == Sign.NEGATIVE:
            return hash(-self._magnitude)
        return hash((self._magnitude, self._sign))

    def __pos__(self) -> Self:
        """Return a copy of this pleccative number."""
        return type(self)(self._magnitude, self._sign)

    def __neg__(self) -> Self:
        """Multiply by -1 (rotating sign by 120 degrees)."""
        if self._magnitude == 0.0:
            return type(self)(0.0, Sign.POSITIVE)
        return type(self)(self._magnitude, self._sign.rotate(Sign.NEGATIVE))

    def __invert__(self) -> Self:
        """Multiply by |1 (rotating sign by 240 degrees)."""
        if self._magnitude == 0.0:
            return type(self)(0.0, Sign.POSITIVE)
        return type(self)(self._magnitude, self._sign.rotate(Sign.PLECCATIVE))

    def __add__(self, other: Pleccative | int | float) -> Pleccative:
        """Combine two pleccative numbers via pairwise cancellation."""
        if (right := self._coerce(other)) is None:
            return NotImplemented
        if self._magnitude == 0.0:
            return +right
        if right._magnitude == 0.0:
            return +self
        if self._sign == right._sign:
            return Pleccative(self._magnitude + right._magnitude, self._sign)
        if self._magnitude == right._magnitude:
            return Pleccative(0.0, Sign.POSITIVE)
        if self._magnitude > right._magnitude:
            return Pleccative(self._magnitude - right._magnitude, self._sign)
        return Pleccative(right._magnitude - self._magnitude, right._sign)

    def __radd__(self, other: int | float) -> Pleccative:
        """Support left-hand addition with real numbers."""
        if (right := self._coerce(other)) is None:
            return NotImplemented
        return right + self

    def __sub__(self, other: Pleccative | int | float) -> Pleccative:
        """Subtract by adding the rotated right operand (a - b == a + (-b))."""
        if (right := self._coerce(other)) is None:
            return NotImplemented
        return self + (-right)

    def __rsub__(self, other: int | float) -> Pleccative:
        """Support left-hand subtraction with real numbers."""
        if (left := self._coerce(other)) is None:
            return NotImplemented
        return left - self

    def __or__(self, other: Pleccative | int | float) -> Pleccative:
        """Combine using binary | (a | b == a + (~b))."""
        if (right := self._coerce(other)) is None:
            return NotImplemented
        return self + (~right)

    def __ror__(self, other: int | float) -> Pleccative:
        """Support left-hand | with real numbers."""
        if (left := self._coerce(other)) is None:
            return NotImplemented
        return left | self

    def __mul__(self, other: Pleccative | int | float) -> Pleccative:
        """Multiply magnitudes and add rotational signs modulo 3."""
        if (right := self._coerce(other)) is None:
            return NotImplemented
        if self._magnitude == 0.0 or right._magnitude == 0.0:
            return Pleccative(0.0, Sign.POSITIVE)
        return Pleccative(
            self._magnitude * right._magnitude,
            self._sign.rotate(right._sign),
        )

    def __rmul__(self, other: int | float) -> Pleccative:
        """Support left-hand multiplication with real numbers."""
        if (right := self._coerce(other)) is None:
            return NotImplemented
        return right * self

    def __truediv__(self, other: Pleccative | int | float) -> Pleccative:
        """Divide magnitudes and subtract rotational signs modulo 3."""
        if (right := self._coerce(other)) is None:
            return NotImplemented
        if right._magnitude == 0.0:
            raise ZeroDivisionError("pleccative division by zero")
        if self._magnitude == 0.0:
            return Pleccative(0.0, Sign.POSITIVE)
        return Pleccative(
            self._magnitude / right._magnitude,
            self._sign.rotate(-int(right._sign)),
        )

    def __rtruediv__(self, other: int | float) -> Pleccative:
        """Support left-hand division with real numbers."""
        if (left := self._coerce(other)) is None:
            return NotImplemented
        return left / self

    def __pow__(self, exponent: int) -> Pleccative:
        """Raise a pleccative number to an integer power."""
        if not isinstance(exponent, int) or isinstance(exponent, bool):
            return NotImplemented
        if exponent == 0:
            return Pleccative(1.0, Sign.POSITIVE)
        if self._magnitude == 0.0:
            if exponent < 0:
                raise ZeroDivisionError("0.0 cannot be raised to a negative power")
            return Pleccative(0.0, Sign.POSITIVE)
        return Pleccative(
            self._magnitude**exponent,
            Sign((int(self._sign) * exponent) % 3),
        )

    def __repr__(self) -> str:
        """Return a representation matching the meme's explicit three-sign notation."""
        if self._magnitude == 0.0:
            return "0"
        formatted = (
            int(self._magnitude) if self._magnitude.is_integer() else self._magnitude
        )
        return f"{self._sign.symbol}{formatted}"

    def __str__(self) -> str:
        """Format the number using +, -, or | sign prefixes."""
        if self._magnitude == 0.0:
            return "0"
        formatted = (
            int(self._magnitude) if self._magnitude.is_integer() else self._magnitude
        )
        return f"{self._sign.symbol}{formatted}"


### pleccative.py ends here
