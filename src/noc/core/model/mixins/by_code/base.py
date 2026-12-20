# ----------------------------------------------------------------------
# By code mixins: shared helpers and base mixin
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

"""
Store-agnostic code lookup helpers and the common get_by_code mixin.

ByCodeMixin
    Common code lookup support: per-model cache and lock, and
    invalidate_code_cache.

This module must not import store-specific ORMs (Django or MongoEngine).
Store-specific mixins live in the sibling :mod:`document` and :mod:`model`
modules.
"""

# Python modules
from contextlib import suppress
from threading import Lock
from typing import Any, ClassVar

# Third-party modules
import cachetools

# Size and TTL of the per-model code lookup caches
CODE_CACHE_MAXSIZE = 100
CODE_CACHE_TTL = 60


class ByCodeMixin:
    """
    Common code lookup support shared by all stores.

    Each subclass gets its own code lookup cache and lock, assigned in
    __init_subclass__. The public lookup methods are provided by the
    store-specific mixin (DocumentByCodeMixin or ModelByCodeMixin).

    Attributes:
        _code_cache: TTL cache for code lookups, one per model class
        _code_lock: Lock protecting the cache
        _code_cache_maxsize: Maximum number of entries in the per-class cache
        _code_cache_ttl: Time to live of cache entries in seconds

    Methods contributed to the class:
        invalidate_code_cache: Drop the cached lookup result for the given code

    Concrete models inherit through the store mixin (DocumentByCodeMixin
    or ModelByCodeMixin), which must be listed before the Document or
    NOCModel base class:

    Example:
        class Object(DocumentByCodeMixin, Document):
            code = StringField(required=True)
    """

    # Provided by the concrete model class (Document or Model)
    objects: Any
    # Provided by the store-specific mixin
    get_by_code_uncached: Any

    _code_cache = cachetools.TTLCache(maxsize=CODE_CACHE_MAXSIZE, ttl=CODE_CACHE_TTL)
    _code_lock = Lock()
    _code_cache_maxsize: ClassVar[int] = CODE_CACHE_MAXSIZE
    _code_cache_ttl: ClassVar[int] = CODE_CACHE_TTL

    @classmethod
    def invalidate_code_cache(cls, code: str) -> None:
        """
        Drop the cached code lookup result for the given code.

        Args:
            code: Object code to invalidate
        """
        with cls._code_lock, suppress(KeyError):
            del cls._code_cache[code]

    def __init_subclass__(cls, **kwargs) -> None:
        """
        Assign a per-class code lookup cache and lock to every subclass.
        """
        super().__init_subclass__(**kwargs)
        cls._code_cache = cachetools.TTLCache(
            maxsize=cls._code_cache_maxsize, ttl=cls._code_cache_ttl
        )
        cls._code_lock = Lock()
