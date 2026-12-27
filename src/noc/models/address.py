# ---------------------------------------------------------------------
# Address object
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import (
    BooleanField,
    DictField,
    IntField,
    ReferenceField,
    StringField,
)
from mongoengine.signals import post_save

# NOC modules
from noc.core.model.mixins.bi.document import DocumentBiSyncMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import PlainReferenceField

from .building import Building
from .remotesystem import RemoteSystem
from .street import Street


class Address(ModelIdMixin, DocumentBiSyncMixin, Document):
    meta = {
        "collection": "addresses",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["building", "street", "remote_id"],
    }
    _model_id = "gis.Address"
    building: Building | None = PlainReferenceField(Building)
    # Address part
    street: Street | None = PlainReferenceField(Street)
    # Number
    num = IntField()
    num2 = IntField()  # Corner number
    num_letter = StringField()
    # Building
    build = IntField()
    build_letter = StringField()
    # Structure
    struct = IntField()
    struct2 = IntField()
    struct_letter = StringField()
    # Estate
    estate = IntField()
    estate2 = IntField()
    estate_letter = StringField()

    data = DictField()

    is_primary = BooleanField(default=True)
    # Reference to remote system object has been imported from
    remote_system = ReferenceField(RemoteSystem)
    # Object id in remote system
    remote_id = StringField()

    @classmethod
    def update_primary(cls, sender, document, **kwargs) -> None:
        """
        Reset other primary addresses from building
        """

        def q(x):
            return x or ""

        def nq(x) -> str:
            if not x:
                x = 0
            return f"{int(x):06}"

        if document.is_primary:
            # Reset other primary addresses
            Address._get_collection().update_many(
                {"building": document.building.id, "id": {"$ne": document.id}},
                {"$set": {"is_primary": False}},
            )
            # Fill sort order
            so = "|".join(
                (str(x) if x else "")
                for x in [
                    document.street.name,
                    q(document.street.short_name),
                    nq(document.num),
                    q(document.num_letter),
                    nq(document.num2),
                    nq(document.build),
                    q(document.build_letter),
                    nq(document.struct),
                    q(document.struct_letter),
                    nq(document.struct2),
                    nq(document.estate),
                    q(document.estate_letter),
                    nq(document.estate2),
                ]
            )
            Building._get_collection().update_one(
                {"_id": document.building.id}, {"$set": {"sort_order": so}}
            )

    def display_ru(self, levels: int = 0, to_level=None, sep: str = ", "):
        """
        Russian-style short display
        Args:
            levels: Number of division levels above street to show
        """
        # House number
        a = []
        if self.num:
            if self.num2:
                n = f"{int(self.num)}/{int(self.num2)}"
            else:
                n = str(self.num)
            if self.num_letter:
                n += self.num_letter
            a.append(f"д. {n}")
        if self.estate:
            if self.estate2:
                n = f"{int(self.estate)}/{int(self.estate2)}"
            else:
                n = str(self.estate)
            if self.estate_letter:
                n += self.estate_letter
            a.append(f"вл. {n}")
        if self.build:
            n = str(self.build)
            if self.build_letter:
                n += self.build_letter
            a.append(f"к. {n}")
        if self.struct:
            if self.struct2:
                n = f"{int(self.struct)}/{int(self.struct2)}"
            else:
                n = str(self.struct)
            if self.struct_letter:
                n += self.struct_letter
            a.append(f"стр. {n}")
        # Add street
        n = []
        if self.street:
            if self.street.short_name:
                if self.street.short_name in RU_SHORT_AFTER:
                    st = f"{self.street.name} {self.street.short_name}"
                else:
                    st = f"{self.street.short_name} {self.street.name}"
            else:
                st = self.street.name
            n.append(f"{st} {' '.join(a)}")
        else:
            n.append(" ".join(a))
        if levels or to_level is not None:
            if to_level is not None:
                levels = 10
            p = self.building.adm_division if self.building else None
            while p and levels:
                if to_level is not None and p.level == to_level:
                    break
                if p.short_name:
                    n = [f"{p.short_name} {p.name}", *n]
                else:
                    n = [p.name, *n]
                p = p.parent
                levels -= 1
        return sep.join(n)

    # @todo: cmp_addr


RU_SHORT_AFTER = {"б-р", "проезд", "пер", "ш"}

# Signals
post_save.connect(Address.update_primary, sender=Address)
