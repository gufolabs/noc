# ----------------------------------------------------------------------
# By name mixins: shared helpers and base mixin
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

"""
Store-agnostic name lookup helpers and the common get_by_name mixin.

ByNameMixin
    Common name lookup support: per-model cache and lock, and
    invalidate_name_cache.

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

# Size and TTL of the per-model name lookup caches
NAME_CACHE_MAXSIZE = 100
NAME_CACHE_TTL = 60


class ByNameMixin:
    """
    Common name lookup support shared by all stores.

    Each subclass gets its own name lookup cache and lock, assigned in
    __init_subclass__. The public lookup methods are provided by the
    store-specific mixin (DocumentByNameMixin or ModelByNameMixin).

    Attributes:
        _name_cache: TTL cache for name lookups, one per model class
        _name_lock: Lock protecting the cache
        _name_cache_maxsize: Maximum number of entries in the per-class cache
        _name_cache_ttl: Time to live of cache entries in seconds

    Methods contributed to the class:
        invalidate_name_cache: Drop the cached lookup result for the given name

    Concrete models inherit through the store mixin (DocumentByNameMixin
    or ModelByNameMixin), which must be listed before the Document or
    NOCModel base class:

    Example:
        class Object(DocumentByNameMixin, Document):
            name = StringField(required=True)
    """

    # Provided by the concrete model class (Document or Model)
    objects: Any
    # Provided by the store-specific mixin
    get_by_name_uncached: Any

    _name_cache = cachetools.TTLCache(maxsize=NAME_CACHE_MAXSIZE, ttl=NAME_CACHE_TTL)
    _name_lock = Lock()
    _name_cache_maxsize: ClassVar[int] = NAME_CACHE_MAXSIZE
    _name_cache_ttl: ClassVar[int] = NAME_CACHE_TTL

    @classmethod
    def invalidate_name_cache(cls, name: str) -> None:
        """
        Drop the cached name lookup result for the given name.

        Args:
            name: Object name to invalidate
        """
        with cls._name_lock, suppress(KeyError):
            del cls._name_cache[name]

    def __init_subclass__(cls, **kwargs) -> None:
        """
        Assign a per-class name lookup cache and lock to every subclass.
        """
        super().__init_subclass__(**kwargs)
        cls._name_cache = cachetools.TTLCache(
            maxsize=cls._name_cache_maxsize, ttl=cls._name_cache_ttl
        )
        cls._name_lock = Lock()
