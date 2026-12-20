# ----------------------------------------------------------------------
# Mongo backend
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import datetime as dt
from pickle import HIGHEST_PROTOCOL, dumps, loads

# Third-party modules
import bson

# NOC modules
from noc.config import config
from noc.core.mongo.connection import get_db

from .base import BaseCache


class MongoCache(BaseCache):
    collection_name = "caches"
    KEY_FIELD = "_id"
    VALUE_FIELD = "v"
    EXPIRES_FIELD = "x"

    @classmethod
    def get_collection(cls):
        if not hasattr(cls, "_collection"):
            cls._collection = get_db()[cls.collection_name]
        return cls._collection

    @classmethod
    def ensure_indexes(cls) -> None:
        """
        Create all necessary indexes. Called by ensure-index
        Returns:
            Result of create all necessary indexes. called by ensure-index.
        """
        cls.get_collection().create_index(cls.EXPIRES_FIELD, expireAfterSeconds=0)

    def get(self, key, default=None, version=None):
        k = self.make_key(key, version)
        now = dt.datetime.now()
        d = self.get_collection().find_one({self.KEY_FIELD: k})
        if d and d[self.EXPIRES_FIELD] > now:
            # Found, not expired
            return loads(d[self.VALUE_FIELD])
        return default

    def set(self, key, value, ttl=None, version=None) -> None:
        """
        Set key
        Returns:
            Result of set key.
        """
        k = self.make_key(key, version)
        ttl = ttl or config.cache.default_ttl
        expires = dt.datetime.now() + dt.timedelta(seconds=ttl)
        self.get_collection().update_one(
            {self.KEY_FIELD: k},
            {
                "$set": {
                    self.VALUE_FIELD: bson.Binary(dumps(value, HIGHEST_PROTOCOL)),
                    self.EXPIRES_FIELD: expires,
                }
            },
            upsert=True,
        )

    def delete(self, key, version=None) -> None:
        k = self.make_key(key, version)
        self.get_collection().delete_one({self.KEY_FIELD: k})
