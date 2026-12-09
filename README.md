# pleccative

A zero-dependency Python implementation of **pleccative numbers**, modelled after Python's built-in `complex` type.

## What is this?

Pleccative numbers are an internet maths meme that asks what happens if you add a third sign—**pleccative** (`|`)—alongside positive (`+`) and negative (`-`), turning the usual two-way number line into a three-way fork radiating from zero at 120° intervals.

The meme originated on 1 December 2026 with a [viral post](https://x.com/kittenfacerb/status/2127567883794628648) on [X](https://x.com/kittenfacerb) by **Snowval (`@kittenfacerb`)** announcing *"i made a third type of number"*, before spreading across [r/mathmemes](https://www.reddit.com/r/mathmemes/), [r/mathematics](https://www.reddit.com/r/mathematics/), and [Lessons in Meme Culture](https://www.youtube.com/@LessonsInMemeCulture) (*"They Invented A Third Number"*).

Because it's a meme rather than real mathematics, there's no single official textbook definition. This library implements a clean, consistent three-way system with 120° sign rotations for multiplication and cancellation for addition.

## Installation

`pleccative` requires **Python 3.11+** and has no runtime dependencies.

With `uv`:

```bash
uv add pleccative
```

Or with `pip`:

```bash
pip install pleccative
```

## Quick start

```python
from pleccative import Pleccative

a = Pleccative("|3")        # From a string (just like complex)
b = Pleccative(-2)          # From a real number
c = Pleccative(5, "|")      # From a non-negative magnitude and sign

print(b * b)    # |4   (negative * negative = pleccative)
print(a * b)    # +6   (pleccative * negative = positive)
print(a * a)    # -9   (pleccative * pleccative = negative)
print(a + 5)    # +2   (different signs cancel)
print(-b)       # |2   (120-degree rotation: + -> - -> | -> +)
print(~a)       # -3   (240-degree rotation: + -> | -> - -> +)
print(c / b)    # -2.5 (exact inverse of multiplication)
print(b ** 3)   # +8   (signs cycle every 3 powers)
```

### Multiplication sign table

| × | `+` | `-` | `\|` |
| :---: | :---: | :---: | :---: |
| **`+`** | `+` | `-` | `\|` |
| **`-`** | `-` | `\|` | `+` |
| **`\|`** | `\|` | `+` | `-` |

## Documentation

Full usage guides and examples are available at [pleccative.davep.dev](https://pleccative.davep.dev/), including the [Getting Started](https://pleccative.davep.dev/getting_started/) guide.

## Licence

Licensed under the [MIT License](LICENSE).

[//]: # (README.md ends here)
