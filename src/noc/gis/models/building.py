# ---------------------------------------------------------------------
# Building object
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
from threading import Lock

# Third-party modules
import bson
import cachetools
from mongoengine.document import Document
from mongoengine.fields import (
    BooleanField,
    DateTimeField,
    DictField,
    EmbeddedDocumentListField,
    IntField,
    ReferenceField,
    StringField,
)

# NOC modules
from noc.core.model.decorator import on_delete_check, on_save
from noc.core.model.mixins.bi.document import DocumentBiSyncMixin
from noc.core.mongo.fields import PlainReferenceField
from noc.main.models.remotesystem import RemoteSystem

from .division import Division
from .entrance import Entrance

id_lock = Lock()


@on_save
@on_delete_check(check=[("gis.Address", "building"), ("inv.CoveredBuilding", "building")])
class Building(DocumentBiSyncMixin, Document):
    meta = {
        "collection": "buildings",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["adm_division", "data", "sort_order", "remote_id"],
    }
    # Administrative division
    adm_division = PlainReferenceField(Division)

    status = StringField(
        choices=[
            ("P", "PROJECT"),
            ("B", "BUILDING"),
            ("R", "READY"),
            ("E", "EVICTED"),
            ("D", "DEMOLISHED"),
        ],
        default="R",
    )
    # Total homes
    homes = IntField()
    # Maximal amount of floors
    floors = IntField()
    entrances = EmbeddedDocumentListField(Entrance)
    has_cellar = BooleanField()
    has_attic = BooleanField()
    postal_code = StringField()
    # Type
    is_administrative = BooleanField(default=False)
    is_habitated = BooleanField(default=False)
    data = DictField()
    start_date = DateTimeField()
    end_date = DateTimeField()
    # Internal field for sorting
    # Filled by primary address trigger
    sort_order = StringField()
    # Reference to remote system object has been imported from
    remote_system = ReferenceField(RemoteSystem)
    # Object id in remote system
    remote_id = StringField()

    _id_cache = cachetools.TTLCache(maxsize=10000, ttl=60)

    @classmethod
    @cachetools.cached(_id_cache, lock=id_lock)
    def get_by_id(cls, oid: str | bson.ObjectId) -> Building | None:
        return Building.objects.filter(id=oid).first()

    @property
    def primary_address(self):
        from .address import Address

        # Try primary address first
        pa = Address.objects.filter(building=self.id, is_primary=True).first()
        if pa:
            return pa
        # Fallback to first address found
        return Address.objects.filter(building=self.id).first()

    def fill_entrances(
        self,
        first_entrance: int = 1,
        first_home: int = 1,
        n_entrances: int = 1,
        first_floor: int = 1,
        last_floor: int = 1,
        homes_per_entrance: int = 1,
    ) -> None:
        e_home = first_home
        for e in range(first_entrance, first_entrance + n_entrances):
            self.entrances.append(
                Entrance(
                    number=str(e),
                    first_floor=str(first_floor),
                    last_floor=str(last_floor),
                    first_home=str(e_home),
                    last_home=str(e_home + homes_per_entrance - 1),
                )
            )
            e_home += homes_per_entrance
        self.save()
