# ----------------------------------------------------------------------
# BI sync mixins
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

"""
BI identifier helpers and synchronization mixins.

bi_hash
    Calculate a stable BI hash value for the given object.
new_bi_id
    Generate a new BI identifier.
BiSyncMixin
    Common bi_id lookup support: per-model lock, cache, and get_by_bi_id.
DocumentBiSyncMixin
    bi_id field support for MongoEngine documents.
DjangoBiSyncMixin
    bi_id field support for Django models.
"""

# Python modules
import struct
from threading import Lock
from typing import Self

# Third-party modules
import bson
import cachetools
from django.db import models
from mongoengine.fields import LongField
from siphash24 import siphash24

# NOC modules
from noc.config import config
from noc.core.typing import SupportsStr

_ZEROx16 = b"\x00" * 16
BI_HASH_MASK = 0x7FFFFFFFFFFFFFFF


def _get_siphash_seed():
    if not config.installation_id:
        # Plain bi_id space
        return _ZEROx16
    # Try to reach globally-unique space
    # Installation name is UUID, giving exact 16 bytes of seed
    # Python modules
    import uuid

    return uuid.UUID(config.installation_id).bytes


SIPHASH_SEED = _get_siphash_seed()

# Size and TTL of the per-model bi_id lookup caches
BI_ID_CACHE_MAXSIZE = 1000
BI_ID_CACHE_TTL = 60


def bi_hash(v: str | SupportsStr) -> int:
    """
    Calculate a stable BI hash value for the given object.

    The object is converted to its string representation and mapped to a
    fixed-size integer hash value. Objects with the same string
    representation produce the same hash value.

    Args:
        v: Object to hash. Must be a string or provide a string representation
            via `__str__`.

    Returns:
        Stable integer hash value limited to the BI hash range.
    """
    if not isinstance(v, str):
        v = str(v)
    bh = siphash24(v.encode(), key=SIPHASH_SEED).digest()
    return int(struct.unpack("!Q", bh)[0] & BI_HASH_MASK)


def new_bi_id() -> int:
    """
    Generate a new BI identifier.

    A unique ObjectId is converted into a stable BI hash value to produce
    a compact integer identifier.

    Returns:
        New BI identifier.
    """
    return bi_hash(bson.ObjectId())


def _bi_id_cache_key(cls: type, bi_id: int) -> tuple[type, int]:
    """
    Build a cache key for bi_id lookups.

    The model class is part of the key so cache entries can be
    prefilled or invalidated on a per-class basis.

    Args:
        cls: Model class the lookup was requested for
        bi_id: BI identifier to look up

    Returns:
        Tuple of (model class, bi_id).
    """
    return cls, bi_id


def _make_get_by_bi_id(cache: cachetools.TTLCache, lock: Lock):
    """
    Build a get_by_bi_id classmethod bound to the given cache.

    Args:
        cache: TTL cache used for lookups
        lock: Lock protecting the cache

    Returns:
        Classmethod returning an object by its BI id.
    """

    @cachetools.cached(cache, lock=lock, key=_bi_id_cache_key)
    def get_by_bi_id(cls, bi_id: int) -> Self | None:
        """
        Return object by its BI id.

        Args:
            bi_id: BI identifier to look up

        Returns:
            Model instance with the given bi_id, or None if not found.
        """
        # Manager is provided by the concrete model class
        return cls.objects.filter(bi_id=bi_id).first()  # type: ignore  # noqa: PGH003

    return classmethod(get_by_bi_id)


class BiSyncMixin:
    """
    Common bi_id support shared by all stores.

    Each subclass gets its own bi_id lookup cache and lock, assigned
    in __init_subclass__.

    Attributes:
        _bi_id_cache: TTL cache for bi_id lookups, one per model class
        _bi_id_lock: Lock protecting the cache

    Methods contributed to the class:
        get_by_bi_id: Return object by its BI id
    """

    _bi_id_cache = cachetools.TTLCache(maxsize=BI_ID_CACHE_MAXSIZE, ttl=BI_ID_CACHE_TTL)
    _bi_id_lock = Lock()
    get_by_bi_id = _make_get_by_bi_id(_bi_id_cache, _bi_id_lock)

    def __init_subclass__(cls, **kwargs) -> None:
        """
        Assign a per-class bi_id lookup cache and a matching cached
        get_by_bi_id method to every subclass.
        """
        super().__init_subclass__(**kwargs)
        cls._bi_id_cache = cachetools.TTLCache(maxsize=BI_ID_CACHE_MAXSIZE, ttl=BI_ID_CACHE_TTL)
        cls._bi_id_lock = Lock()
        cls.get_by_bi_id = _make_get_by_bi_id(cls._bi_id_cache, cls._bi_id_lock)


class DocumentBiSyncMixin(BiSyncMixin):
    """
    bi_id field support for MongoEngine documents.

    Attributes:
        bi_id: Unique, required BI identifier with auto-generated default
    """

    bi_id: int = LongField(unique=True, required=True, default=new_bi_id)


class DjangoBiSyncMixin(BiSyncMixin, models.Model):
    """
    bi_id field support for Django models.

    The mixin is an abstract model, so the field is registered in the
    concrete model _meta.

    Attributes:
        bi_id: Unique, non-null BI identifier with auto-generated default
    """

    bi_id: int = models.BigIntegerField(unique=True, null=False, default=new_bi_id)

    class Meta:
        abstract = True
