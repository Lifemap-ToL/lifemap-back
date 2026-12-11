"""
Utility functions.
"""

from typing import Any


def flatten(x: Any) -> Any:
    """
    Utility function to convert any one element list to the element value.

    Parameters
    ----------
    x : Any
        Value to flatten.

    Returns
    -------
    Any
        x[0] if x is a list of length 1, otherwise x
    """
    return x[0] if isinstance(x, list) and len(x) == 1 else x
