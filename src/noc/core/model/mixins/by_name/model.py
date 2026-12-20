# ----------------------------------------------------------------------
# By name mixin for Django models
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

"""
Name lookup support for Django models.

This module imports Django only, never MongoEngine.
"""

# Python modules
from contextlib import suppress
from typing import Self

from .base import ByNameMixin


class ModelByNameMixin(ByNameMixin):
    """
    Name lookup support for Django models.

    When inheriting, the mixin must be listed before the NOCModel base
    class so that its methods take precedence in the method resolution
    order.

    Methods contributed to the class:
        get_by_name: Return object by its name (cached)
        get_by_name_uncached: Return object by its name without using the cache

    Example:
        class Project(ModelByNameMixin, NOCModel):
            name = models.CharField(max_length=128)
    """

    @classmethod
    def get_by_name(cls, name: str) -> Self | None:
        """
        Return object by its name.

        The result is cached in the per-class in-memory cache.

        Args:
            name: Object name to look up

        Returns:
            Model instance with the given name, or None if not found.
        """
        with cls._name_lock, suppress(KeyError):
            return cls._name_cache[name]
        r = cls.get_by_name_uncached(name)
        if r is not None:
            with cls._name_lock, suppress(ValueError):
                cls._name_cache[name] = r
        return r

    @classmethod
    def get_by_name_uncached(cls, name: str) -> Self | None:
        """
        Return object by its name without using the cache.

        Args:
            name: Object name to look up

        Returns:
            Model instance with the given name, or None if not found.
        """
        return cls.objects.filter(name=name).first()
