# ---------------------------------------------------------------------
# Forwarding Instance model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
from collections.abc import Iterator

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import ListField, StringField

# NOC modules
from noc.config import config
from noc.core.change.decorator import change
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField

from .managedobject import ManagedObject


@change(audit=False)
@on_delete_check(ignore=[("inv.SubInterface", "forwarding_instance")])
class ForwardingInstance(ModelIdMixin, DocumentByIdMixin, Document):
    """
    Non-default forwarding instances
    """

    meta = {
        "collection": "forwardinginstances",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["managed_object", "name"],
    }
    _model_id = "inv.ForwardingInstance"
    managed_object: ManagedObject | None = ForeignKeyField(ManagedObject)
    type = StringField(
        choices=[(x, x) for x in ("table", "bridge", "vrf", "vll", "vpls", "evpn", "vxlan")],
        default="table",
    )
    virtual_router = StringField(required=False)
    name = StringField()
    # VRF/VPLS
    vpn_id = StringField(required=False)
    rd = StringField(required=False)
    rt_export = ListField(StringField(required=False))
    rt_import = ListField(StringField(required=False))

    def __str__(self) -> str:
        return (
            f"{self.managed_object.name}: {self.name or 'default'}"
            if self.managed_object
            else (f"{self.name or 'default'}")
        )

    def iter_changed_datastream(self, changed_fields=None) -> Iterator[tuple[str, int]]:
        if config.datastream.enable_managedobject and self.managed_object is not None:
            yield "managedobject", self.managed_object.id

    def delete(self, *args, **kwargs) -> None:
        # Delete subinterfaces
        for si in self.subinterface_set.all():
            si.delete()
        # Delete forwarding instance
        super().delete(*args, **kwargs)

    @property
    def subinterface_set(self):
        # Avoid circular references
        from .subinterface import SubInterface

        return SubInterface.objects.filter(forwarding_instance=self.id)
