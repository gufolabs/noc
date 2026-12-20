# ----------------------------------------------------------------------
# By id mixins: shared helpers and base mixin
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

"""
Store-agnostic id lookup helpers and the common get_by_id mixin.

ByIdMixin
    Common id lookup support: per-model cache and lock, and
    invalidate_id_cache.

This module must not import store-specific ORMs (Django or MongoEngine).
Store-specific mixins live in the sibling :mod:`document` and :mod:`model`
modules.
"""

# Python modules
import operator
from contextlib import suppress
from threading import Lock
from typing import Any, ClassVar

# Third-party modules
import cachetools

# Size and TTL of the per-model id lookup caches
ID_CACHE_MAXSIZE = 1000
ID_CACHE_TTL = 60


class ByIdMixin:
    """
    Common id lookup support shared by all stores.

    Each subclass gets its own id lookup cache and lock, assigned in
    __init_subclass__. The public lookup methods are provided by the
    store-specific mixin (DocumentByIdMixin or ModelByIdMixin).

    Attributes:
        _id_cache: TTL cache for id lookups, one per model class
        _id_lock: Lock protecting the cache
        _id_cache_maxsize: Maximum number of entries in the per-class cache
        _id_cache_ttl: Time to live of cache entries in seconds
        _id_l2_key: External cache key mask, e.g. "managedobject-id-%s".
            None disables the external cache level
        _id_l2_version: External cache version
        _id_l2_ttl: Time to live of external cache entries in seconds.
            None uses the backend default

    Methods contributed to the class:
        invalidate_id_cache: Drop the cached lookup result for the given id

    Concrete models inherit through the store mixin (DocumentByIdMixin
    or ModelByIdMixin), which must be listed before the Document or
    NOCModel base class:

    Example:
        class Object(DocumentByIdMixin, Document):
            name = StringField(required=True)
    """

    # Provided by the concrete model class (Document or Model)
    objects: Any
    # Provided by the store-specific mixin
    get_by_id_uncached: Any

    _id_cache = cachetools.TTLCache(maxsize=ID_CACHE_MAXSIZE, ttl=ID_CACHE_TTL)
    _id_lock = Lock()
    _id_cache_maxsize: ClassVar[int] = ID_CACHE_MAXSIZE
    _id_cache_ttl: ClassVar[int] = ID_CACHE_TTL
    _id_l2_key: ClassVar[str | None] = None
    _id_l2_version: ClassVar[int] = 0
    _id_l2_ttl: ClassVar[int | None] = None

    @classmethod
    def invalidate_id_cache(cls, oid: Any) -> None:
        """
        Drop the cached id lookup result for the given id.

        Both cache levels are invalidated: the in-memory cache and, when
        configured via _id_l2_key, the external cache.

        Args:
            oid: Object identifier to invalidate
        """
        if cls._id_l2_key is None:
            with cls._id_lock, suppress(KeyError):
                del cls._id_cache[oid]
            return
        # NOC modules
        from noc.core.cache.base import cache as x_cache

        k = cls._id_l2_key % (oid,)
        with cls._id_lock, suppress(KeyError):
            del cls._id_cache[k]
        x_cache.delete(k, version=cls._id_l2_version)

    def __init_subclass__(cls, **kwargs) -> None:
        """
        Assign a per-class id lookup cache and lock to every subclass.

        When an external cache level is configured via _id_l2_key, the
        inherited get_by_id method is replaced with a version that also
        uses the external cache.
        """
        super().__init_subclass__(**kwargs)
        cls._id_cache = cachetools.TTLCache(maxsize=cls._id_cache_maxsize, ttl=cls._id_cache_ttl)
        cls._id_lock = Lock()
        if cls._id_l2_key is not None:
            # NOC modules
            from noc.core.cache.decorator import cachedmethod

            cls.get_by_id = classmethod(
                cachedmethod(
                    cache=operator.attrgetter("_id_cache"),
                    key=cls._id_l2_key,
                    lock=operator.attrgetter("_id_lock"),
                    ttl=cls._id_l2_ttl,
                    version=cls._id_l2_version,
                )(cls.get_by_id_uncached.__func__)
            )
