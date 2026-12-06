"""A Python implementation of pleccative numbers."""

##############################################################################
# Python imports.
from importlib.metadata import version

######################################################################
# Main library information.
__author__ = "Dave Pearson"
__copyright__ = "Copyright 2026, Dave Pearson"
__credits__ = ["Dave Pearson"]
__maintainer__ = "Dave Pearson"
__email__ = "davep@davep.org"
__version__: str = version("pleccative")
__licence__ = "MIT"

##############################################################################
# Local imports.
from .pleccative import Pleccative, Sign

##############################################################################
# Module exports.
__all__ = ["Pleccative", "Sign"]

### __init__.py ends here
