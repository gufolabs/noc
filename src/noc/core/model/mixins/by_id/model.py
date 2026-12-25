# ----------------------------------------------------------------------
# By id mixin for Django models
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

"""
Id lookup support for Django models.

This module imports Django only, never MongoEngine.
"""

# Python modules
from contextlib import suppress
from typing import Self

# Third-party modules
from django.db.models import Manager

from .base import ByIdMixin


class ModelByIdMixin(ByIdMixin):
    """
    Id lookup support for Django models.

    When inheriting, the mixin must be listed before the NOCModel base
    class so that its methods take precedence in the method resolution
    order.

    Attributes:
        objects: The Django manager for the concrete model class

    Methods contributed to the class:
        get_by_id: Return object by its id (cached)
        get_by_id_uncached: Return object by its id without using caches

    When the class configures _id_l2_key, the inherited get_by_id is
    replaced in __init_subclass__ with a version that also uses the
    external cache.

    Example:
        class Project(ModelByIdMixin, NOCModel):
            name = models.CharField(max_length=128)
    """

    # The concrete model class provides the manager instance
    objects: Manager

    @classmethod
    def get_by_id(cls, oid: int) -> Self | None:
        """
        Return object by its id.

        The result is cached in the per-class in-memory cache.

        Args:
            oid: Object identifier to look up

        Returns:
            Model instance with the given id, or None if not found.
        """
        with cls._id_lock, suppress(KeyError):
            return cls._id_cache[oid]
        r = cls.get_by_id_uncached(oid)
        if r is not None:
            with cls._id_lock, suppress(ValueError):
                cls._id_cache[oid] = r
        return r

    @classmethod
    def get_by_id_uncached(cls, oid: int) -> Self | None:
        """
        Return object by its id without using caches.

        Args:
            oid: Object identifier to look up

        Returns:
            Model instance with the given id, or None if not found.
        """
        return cls.objects.filter(id=oid).first()  # noqa: PGH003
