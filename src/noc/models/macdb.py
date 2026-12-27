# ---------------------------------------------------------------------
# MAC Database
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import datetime as dt

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import DateTimeField, IntField, StringField

# NOC modules
from noc.core.mac import MAC
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField

from .interface import Interface
from .maclog import MACLog
from .managedobject import ManagedObject


class MACDB(ModelIdMixin, Document):
    """
    Customer MAC address database
    """

    meta = {
        "collection": "macs",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["mac", "interface"],
    }
    _model_id = "inv.MACDB"
    # Todo: Add Validation
    mac = StringField()
    vlan = IntField()
    managed_object: ManagedObject | None = ForeignKeyField(ManagedObject)
    interface: Interface | None = PlainReferenceField(Interface)
    last_changed = DateTimeField()

    def __str__(self) -> str:
        return str(self.mac)

    def save(self, *args, **kwargs):
        self.mac = MAC(self.mac)
        if not self.last_changed:
            self.last_changed = dt.datetime.now()
        try:
            super().save(*args, **kwargs)
        except Exception as e:
            msg = f"{e.__doc__}: {e.message}"
            raise ValueError(msg) from e

    @classmethod
    def submit(cls, mac, vc_domain, vlan, interface, timestamp=None) -> bool:
        """
        Submit mac to database
        Returns True if database been changed
        Args:
            vc_domain:
            vlan:
        """
        if not timestamp:
            timestamp = dt.datetime.now()
        managed_object = interface.managed_object
        mac = MAC(mac)
        vcd = vc_domain.id if vc_domain else None
        m = MACDB.objects.filter(mac=mac, vc_domain=vcd).first()
        if m:
            if managed_object != m.managed_object or interface != m.interface or vlan != m.vlan:
                # Database change, write history
                MACLog(
                    timestamp=m.last_changed,
                    mac=mac,
                    vc_domain_name=vc_domain.name if vc_domain else None,
                    vlan=m.vlan,
                    managed_object_name=m.managed_object.name if m.managed_object else None,
                    interface_name=m.interface.name if m.interface else None,
                ).save()
                m.vlan = vlan
                m.managed_object = managed_object
                m.interface = interface
                m.last_changed = timestamp
                m.save()
                return True
            return False
        MACDB(
            mac=mac,
            vc_domain=vc_domain,
            vlan=vlan,
            managed_object=managed_object,
            interface=interface,
            last_changed=timestamp,
        ).save()
        return True
