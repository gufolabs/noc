# ----------------------------------------------------------------------
# By id mixin for MongoEngine documents
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

"""
Id lookup support for MongoEngine documents.

This module imports bson only, never Django.
"""

# Python modules
from contextlib import suppress
from typing import Self

# Third-party modules
from bson import ObjectId

from .base import ByIdMixin


class DocumentByIdMixin(ByIdMixin):
    """
    Id lookup support for MongoEngine documents.

    When inheriting, the mixin must be listed before the Document base
    class so that its methods take precedence in the method resolution
    order.

    Methods contributed to the class:
        get_by_id: Return object by its id (cached)
        get_by_id_uncached: Return object by its id without using caches

    When the class configures _id_l2_key, the inherited get_by_id is
    replaced in __init_subclass__ with a version that also uses the
    external cache.

    Example:
        class Object(DocumentByIdMixin, Document):
            name = StringField(required=True)
    """

    @classmethod
    def get_by_id(cls, oid: str | int | ObjectId) -> Self | None:
        """
        Return object by its id.

        The result is cached in the per-class in-memory cache.

        Args:
            oid: Object identifier to look up

        Returns:
            Document instance with the given id, or None if not found.
        """
        with cls._id_lock, suppress(KeyError):
            return cls._id_cache[oid]
        r = cls.get_by_id_uncached(oid)
        if r is not None:
            with cls._id_lock, suppress(ValueError):
                cls._id_cache[oid] = r
        return r

    @classmethod
    def get_by_id_uncached(cls, oid: str | int | ObjectId) -> Self | None:
        """
        Return object by its id without using caches.

        Args:
            oid: Object identifier to look up

        Returns:
            Document instance with the given id, or None if not found.
        """
        # The concrete Document subclass provides the objects manager
        return cls.objects.filter(id=oid).first()  # noqa: PGH003 # ty: ignore[missing-attribute]
