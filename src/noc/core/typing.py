# ----------------------------------------------------------------------
# typing definitions
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------
"""
Attributes:
    SENTINEL: A unique sentinel object used to distinguish missing values
        from values explicitly stored as None or other valid values.
"""

# Python modules
from typing import Protocol


class _Sentinel:
    """Sentinel object implementation."""

    def __repr__(self) -> str:
        """Return the sentinel representation.

        Returns:
            String representation of the sentinel object.
        """
        return "SENTINEL"


SENTINEL = _Sentinel()


class AsResource(Protocol):
    """
    Defines as_resource method, which convert
    an instance or its part to a resource reference.
    """

    def as_resource(self, path: str | None = None) -> str: ...


class SupportsStr(Protocol):
    """
    Defines `__str__` function and supports `str()`
    """

    def __str__(self) -> str: ...
