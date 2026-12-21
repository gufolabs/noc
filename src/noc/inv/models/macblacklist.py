# ----------------------------------------------------------------------
# MACBlacklist model
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from pathlib import Path
from threading import Lock
from typing import NamedTuple

# Third-party modules
import cachetools
from mongoengine.document import Document, EmbeddedDocument
from mongoengine.fields import BooleanField, EmbeddedDocumentListField, StringField, UUIDField

# NOC modules
from noc.core.collection.config import CollectionConfig
from noc.core.mac import MAC
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import PlainReferenceField
from noc.core.path import safe_json_path
from noc.core.prettyjson import to_json
from noc.inv.models.platform import Platform
from noc.inv.models.vendor import Vendor

_list_lock = Lock()


class ListItem(NamedTuple):
    from_mac: str
    to_mac: str
    is_duplicated: bool
    is_ignored: bool


class MACBlacklistAffected(EmbeddedDocument):
    vendor = PlainReferenceField(Vendor)
    platform = PlainReferenceField(Platform)

    def __str__(self):
        if self.platform:
            return f"{self.vendor.name}:{self.platform.name}"
        return self.vendor.name

    def to_json(self) -> str:
        r = {"vendor__code": self.vendor.code}
        if self.platform:
            r["platform__name"] = self.platform.name
        return r


class MACBlacklist(ModelIdMixin, Document):
    meta = {
        "collection": "macblacklist",
        "strict": False,
        "auto_create_index": False,
    }
    _model_id = "inv.MACBlacklist"

    _json_collection = CollectionConfig(
        name="inv.macblacklist",
        depends_on=["inv.vendors", "inv.platforms"],
    )

    name = StringField(unique=True, required=True)
    # Unique id
    uuid = UUIDField(binary=True)
    from_mac = StringField()
    to_mac = StringField()
    description = StringField()
    affected = EmbeddedDocumentListField(MACBlacklistAffected)
    is_duplicated = BooleanField(default=False)
    is_ignored = BooleanField(default=False)

    _list_cache = cachetools.TTLCache(100, ttl=60)

    def __str__(self):
        return self.name

    def clean(self) -> None:
        super().clean()
        self.from_mac = str(MAC(self.from_mac))
        self.to_mac = str(MAC(self.to_mac))
        if self.from_mac > self.to_mac:
            self.from_mac, self.to_mac = self.to_mac, self.from_mac

    def to_json(self) -> str:
        r = {
            "name": self.name,
            "$collection": self._json_collection.name,
            "uuid": self.uuid,
            "from_mac": self.from_mac,
            "to_mac": self.to_mac,
            "affected": [a.to_json() for a in self.affected],
            "is_duplicated": self.is_duplicated,
            "is_ignored": self.is_ignored,
        }
        if self.description:
            r["description"] = self.description
        return to_json(
            r,
            order=[
                "name",
                "$collection",
                "uuid",
                "from_mac",
                "to_mac",
                "description",
                "is_duplicated",
                "is_ignored",
                "affected",
            ],
        )

    def get_json_path(self) -> Path:
        return safe_json_path(self.name)

    @classmethod
    @cachetools.cached(_list_cache, lock=_list_lock)
    def _get_blacklist(cls) -> list[ListItem]:
        return [
            ListItem(
                from_mac=MAC(d.from_mac),
                to_mac=MAC(d.to_mac),
                is_duplicated=d.is_duplicated,
                is_ignored=d.is_ignored,
            )
            for d in cls.objects.all()
        ]

    @classmethod
    def is_banned_mac(cls, mac: str, is_duplicated: bool = False, is_ignored: bool = False) -> bool:
        """
        Check if mac is banned for specified reason
        Args:
            mac:
            is_duplicated: Check MAC is duplicated flag
            is_ignored: Check MAC is ignored flag
        """
        m = MAC(mac)
        for item in cls._get_blacklist():
            if item.from_mac <= m <= item.to_mac:
                if is_duplicated and item.is_duplicated:
                    return True
                if is_ignored and item.is_ignored:
                    return True
        return False
