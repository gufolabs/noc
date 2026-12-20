# ----------------------------------------------------------------------
# By code mixin for MongoEngine documents
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

"""
Code lookup support for MongoEngine documents.

This module imports bson only, never Django.
"""

# Python modules
from contextlib import suppress
from typing import Self

from .base import ByCodeMixin


class DocumentByCodeMixin(ByCodeMixin):
    """
    Code lookup support for MongoEngine documents.

    When inheriting, the mixin must be listed before the Document base
    class so that its methods take precedence in the method resolution
    order.

    Methods contributed to the class:
        get_by_code: Return object by its code (cached)
        get_by_code_uncached: Return object by its code without using the cache

    Example:
        class Object(DocumentByCodeMixin, Document):
            code = StringField(required=True)
    """

    @classmethod
    def get_by_code(cls, code: str) -> Self | None:
        """
        Return object by its code.

        The result is cached in the per-class in-memory cache.

        Args:
            code: Object code to look up

        Returns:
            Document instance with the given code, or None if not found.
        """
        with cls._code_lock, suppress(KeyError):
            return cls._code_cache[code]
        r = cls.get_by_code_uncached(code)
        if r is not None:
            with cls._code_lock, suppress(ValueError):
                cls._code_cache[code] = r
        return r

    @classmethod
    def get_by_code_uncached(cls, code: str) -> Self | None:
        """
        Return object by its code without using the cache.

        Args:
            code: Object code to look up

        Returns:
            Document instance with the given code, or None if not found.
        """
        return cls.objects.filter(code=code).first()
