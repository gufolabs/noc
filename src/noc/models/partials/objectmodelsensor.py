# ---------------------------------------------------------------------
# ObjectModelSensor
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    IntField,
    StringField,
)

# NOC modules
from noc.core.mongo.fields import PlainReferenceField

from ..measurementunits import MeasurementUnits


class ObjectModelSensor(EmbeddedDocument):
    # Sensor name, may be duplicated for various collection methods
    name = StringField()
    description = StringField()
    units = PlainReferenceField(MeasurementUnits)
    # Register address for modbus access
    modbus_register = IntField()
    # Register address for modbus access
    modbus_format = StringField()
    # OID for SNMP access
    snmp_oid = StringField()

    def __str__(self) -> str:
        return str(self.name)

    @property
    def json_data(self) -> dict[str, Any]:
        r = {"name": self.name}
        if self.description:
            r["description"] = self.description
        r["units__code"] = self.units.code
        if self.modbus_register:
            r["modbus_register"] = self.modbus_register
            r["modbus_format"] = self.modbus_format
        if self.snmp_oid:
            r["snmp_oid"] = self.snmp_oid
        return r
