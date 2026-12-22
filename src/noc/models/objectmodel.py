# ---------------------------------------------------------------------
# ObjectModel model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports

# Python modules
from collections.abc import Iterable
from pathlib import Path
from threading import Lock
from typing import Any, ClassVar
from uuid import UUID

# Third-party modules
import cachetools
from bson import ObjectId
from mongoengine.document import Document
from mongoengine.fields import (
    EmbeddedDocumentListField,
    EnumField,
    ListField,
    ObjectIdField,
    StringField,
    UUIDField,
)
from pymongo import DeleteOne, InsertOne

# NOC modules
from noc.core.change.decorator import change
from noc.core.collection.config import CollectionConfig
from noc.core.model.decorator import on_delete_check, on_save
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.by_name.document import DocumentByNameMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import PlainReferenceField
from noc.core.path import safe_json_path
from noc.core.prettyjson import to_json
from noc.models.partials.crossing import Crossing  # noqa: F401
from noc.models.partials.modeitem import ModeItem  # noqa: F401
from noc.models.partials.objectmodel_modelattr import ModelAttr  # noqa: F401
from noc.models.partials.objectmodelconnection import ObjectModelConnection  # noqa: F401
from noc.models.partials.objectmodelsensor import ObjectModelSensor  # noqa: F401
from noc.models.partials.protocolvariantitem import ProtocolVariantItem  # noqa: F401
from noc.models.types.containertype import ContainerType  # noqa: F401
from noc.models.types.objectmodel_consts import rx_composite_pins_validate  # noqa: F401
from noc.models.types.xcvrporttype import XcvrPortType  # noqa: F401

from .connectionrule import ConnectionRule
from .connectiontype import ConnectionType
from .facade import Facade
from .glyph import Glyph
from .label import Label
from .unknownmodel import UnknownModel
from .vendor import Vendor

id_lock = Lock()


@change
@on_delete_check(check=[("inv.ModelMapping", "model"), ("inv.Object", "model")])
@on_save
class ObjectModel(ModelIdMixin, DocumentByNameMixin, DocumentByIdMixin, Document):
    """
    Equipment vendor
    """

    _model_id = "inv.ObjectModel"

    _name_cache_maxsize: ClassVar[int] = 1000

    meta = {
        "collection": "objectmodels",
        "strict": False,
        "auto_create_index": False,
        "indexes": [
            ("vendor", "data.interface", "data.attr", "data.value"),
            ("data.interface", "data.attr", "data.value"),
            "labels",
        ],
    }

    _json_collection = CollectionConfig(
        name="inv.objectmodels",
        depends_on=["inv.vendors", "inv.connectionrules", "pm.measurementunits"],
        unique_fields=["name", "uuid"],
    )

    name = StringField(unique=True, required=True)
    uuid = UUIDField(binary=True)
    description = StringField()
    short_label = StringField(required=False)
    vendor: Vendor = PlainReferenceField(Vendor)
    container_type = EnumField(ContainerType, default=ContainerType.NONE, required=False)
    connection_rule: ConnectionRule = PlainReferenceField(ConnectionRule, required=False)
    # Connection rule context
    cr_context = StringField(required=False)
    # Modes
    modes = EmbeddedDocumentListField(ModeItem, required=False)
    data = EmbeddedDocumentListField(ModelAttr)
    connections = EmbeddedDocumentListField(ObjectModelConnection)
    # Static crossings
    cross = EmbeddedDocumentListField(Crossing)
    sensors = EmbeddedDocumentListField(ObjectModelSensor)
    plugins = ListField(StringField(), required=False)
    # Facades
    front_facade = PlainReferenceField(Facade, required=False)
    rear_facade = PlainReferenceField(Facade, required=False)
    # Glyph for navigation tree
    glyph = PlainReferenceField(Glyph, required=False)
    # Labels
    labels = ListField(StringField())
    _model_cache = cachetools.TTLCache(maxsize=10000, ttl=60)
    _uuid_cache = cachetools.TTLCache(maxsize=1000, ttl=60)

    def __str__(self):
        return self.name

    @classmethod
    @cachetools.cached(_uuid_cache, lock=id_lock)
    def get_by_uuid(cls, uuid: UUID) -> ObjectModel | None:
        return ObjectModel.objects.filter(uuid=uuid).first()

    def get_short_label(self) -> str:
        """
        Get label for schemes.

        Use short_label, if defined.
        Compose label otherwise.

        Returns:
            Short label for schemes.
        """
        if self.short_label:
            return self.short_label
        parts = []
        if self.vendor.code:
            parts.append(self.vendor.code[0])
        else:
            parts.append(self.vendor.full_name)
        parts.append(self.name.split("|")[-1].strip())
        return " ".join(parts)

    def get_data(
        self,
        interface: str,
        key: str,
        connection: str | None = None,
        **params,
    ) -> Any:
        """
        Context ?
        Args:
            interface: Model Interface name for data
            key: Data key on Model Interface
            connection: Data for connection
            params: Data configuration context
        """
        if connection:
            c = self.get_model_connection(connection)
            if not c:
                msg = f"Unknown connection: {c}"
                raise ValueError(msg)
            data = c.data
        else:
            data = self.data
        for item in data:
            if item.interface == interface and item.attr == key:
                return item.value
        return None

    def on_save(self) -> None:
        # Fix connections
        if hasattr(self, "_changed_fields") and "connections" in self._changed_fields:
            self._ensure_connection_names()
        # Update connection cache
        ModelConnectionsCache.update_for_model(self)
        # Exclude all part numbers from unknown models
        self.clear_unknown_models()

    def has_connection(self, name: str) -> bool:
        if self.get_model_connection(name) is None:
            # Check twinax virtual connection
            return self.get_data("twinax", "twinax") and self.get_data("twinax", "alias") == name
        return True

    def has_connection_cross(self, name: str) -> bool:
        if self.get_model_connection(name).cross_direction:
            return True
        return any(name in (c.input, c.output) for c in self.cross)

    def iter_connection_proposals(self, name: str) -> Iterable[tuple[ObjectId, str]]:
        """
        Iterate possible connections from given one.

        Args:
            name: Connection name

        Returns:
            Yield tuples of (model id, connection names)
        """
        cn = self.get_model_connection(name)
        if not cn:
            return  # Connection not found
        c_types = cn.type.get_compatible_types(cn.gender)
        og = ConnectionType.OPPOSITE_GENDER[cn.gender]
        for cc in ModelConnectionsCache.objects.filter(type__in=c_types, gender=og):
            yield cc.model, cc.name

    def get_model_connection(self, name: str) -> ObjectModelConnection | None:
        for c in self.connections:
            if c.name == name or (c.internal_name and c.internal_name == name):
                return c
        return None

    @classmethod
    def check_connection(
        cls, lc: ObjectModelConnection, rc: ObjectModelConnection
    ) -> tuple[bool, str]:
        """ """
        # Check genders are compatible
        r_gender = ConnectionType.OPPOSITE_GENDER[rc.gender]
        if lc.gender != r_gender:
            return False, f"Incompatible genders: {lc.gender} - {rc.gender}"
        # Check directions are compatible
        if (
            (lc.direction == "i" and rc.direction != "o")
            or (lc.direction == "o" and rc.direction != "i")
            or (lc.direction == "s" and rc.direction != "s")
        ):
            return False, f"Incompatible directions: {lc.direction} - {rc.direction}"
        # Check types are compatible
        c_types = lc.type.get_compatible_types(lc.gender)
        if rc.type.id not in c_types:
            return False, f"Incompatible connection types: {lc.type.name} - {rc.type.name}"
        return True, ""

    @classmethod
    def get_model(cls, vendor: Vendor, part_no: list[str] | str) -> ObjectModel | None:
        """
        Get ObjectModel by part part_no,
        Search order:
            * NOC model name
            * asset.part_no* value (Part numbers)
            * asset.order_part_no* value (FRU numbers)
        """
        if isinstance(part_no, list):
            for p in part_no:
                m = cls._get_model(vendor, p)
                if m:
                    return m
            return None
        return cls._get_model(vendor, part_no)

    @classmethod
    @cachetools.cached(_model_cache, lock=id_lock)
    def _get_model(cls, vendor: Vendor, part_no: str) -> ObjectModel | None:
        """
        Get ObjectModel by part part_no,
        Search order:
            * NOC model name
            * asset.part_no* value (Part numbers)
            * asset.order_part_no* value (FRU numbers)
        """
        # Check for model name
        if " | " in part_no:
            m = ObjectModel.objects.filter(name=part_no).first()
            if m:
                return m
        # Check for asset_part_no
        m = ObjectModel.objects.filter(
            vendor=vendor.id,
            data__match={"interface": "asset", "attr": "part_no", "value": part_no},
        ).first()
        if m:
            return m
        m = ObjectModel.objects.filter(
            vendor=vendor.id,
            data__match={"interface": "asset", "attr": "order_part_no", "value": part_no},
        ).first()
        if m:
            return m
        # Not found
        # Fallback and search by unique part no
        oml = list(
            ObjectModel.objects.filter(
                data__match={"interface": "asset", "attr": "part_no", "value": part_no}
            )
        )
        if len(oml) == 1:
            # Unique match found
            return oml[0]
        oml = list(
            ObjectModel.objects.filter(
                data__match={"interface": "asset", "attr": "order_part_no", "value": part_no}
            )
        )
        if len(oml) == 1:
            # Unique match found
            return oml[0]
        # Nothing found
        return None

    def get_outer(self) -> ObjectModelConnection | None:
        """
        Get outer connection if any.
        """
        for c in self.connections:
            if c.is_outer:
                return c
        return None

    @property
    def json_data(self) -> dict[str, Any]:
        r = {
            "name": self.name,
            "$collection": self._json_collection.name,
            "uuid": self.uuid,
            "description": self.description,
            "vendor__code": self.vendor.code[0],
            "data": [c.json_data for c in self.data],
            "connections": [c.json_data for c in self.connections],
        }
        if self.container_type and self.container_type.is_container:
            r["container_type"] = self.container_type.value
        if self.short_label:
            r["short_label"] = self.short_label
        if self.glyph:
            r["glyph__name"] = self.glyph.name
        if self.cross:
            r["cross"] = [s.json_data for s in self.cross]
        if self.sensors:
            r["sensors"] = [s.json_data for s in self.sensors]
        if self.connection_rule:
            r["connection_rule__name"] = self.connection_rule.name
        if self.cr_context:
            r["cr_context"] = self.cr_context
        if self.modes:
            r["modes"] = [s.json_data for s in self.modes]
        if self.plugins:
            r["plugins"] = self.plugins
        if self.front_facade:
            r["front_facade__name"] = self.front_facade.name
        if self.rear_facade:
            r["rear_facade__name"] = self.rear_facade.name
        if self.labels:
            r["labels"] = self.labels
        return r

    def to_json(self) -> str:
        return to_json(
            self.json_data,
            order=[
                "name",
                "$collection",
                "uuid",
                "vendor__code",
                "description",
                "container_type",
                "connection_rule__name",
                "cr_context",
                "plugins",
                "labels",
            ],
        )

    def get_json_path(self) -> Path:
        return safe_json_path(self.name)

    def clear_unknown_models(self) -> None:
        """
        Exclude model's part numbers from unknown models
        """
        part_no = (self.get_data("asset", "part_no") or []) + (
            self.get_data("asset", "order_part_no") or []
        )
        if part_no:
            vendor = self.vendor
            if isinstance(vendor, str):
                vendor = Vendor.get_by_id(vendor)
            UnknownModel.clear_unknown(vendor.code, part_no)

    def iter_effective_labels(self):
        return []

    @classmethod
    def can_set_label(cls, label):
        return Label.get_effective_setting(label, "enable_objectmodel")

    def iter_next_connections(self, start: str, n: int) -> Iterable[ObjectModelConnection]:
        """
        Iterate up to n compatible next connections.

        Connections will be compatible with `start`.

        Attributes:
            start: Starting connection name.
            n: Amount of next connections.

        Returns:
            Yields connection objects.
        """
        scn: ObjectModelConnection | None = None
        for cn in self.connections:
            # Wait for start
            if not scn:
                if cn.name == start:
                    scn = cn
                continue
            # Check compatibility
            # @todo: Consider compatible types
            if not (
                cn.direction == scn.direction
                and cn.gender == scn.gender
                and cn.type.id == scn.type.id
            ):
                return
            # Compatible
            yield cn
            n -= 1
            # Check for finish
            if not n:
                return

    @property
    def glyph_css_class(self) -> str | None:
        # Explicitly defined glyph
        if self.glyph:
            return self.glyph.css_class
        # Pre-defined glyphs
        # Rack
        if self.container_type and self.container_type.is_rack():
            return "gf rack-o"
        # Chassis
        if self.container_type and self.container_type.is_chassis():
            return "gf chassis-s"
        # Linecard
        if self.is_linecard():
            return "gf linecard-o"
        # Transceiver
        if self.is_xcvr():
            pt = self.get_xcvr_port_type()
            return pt.glyph_css_class()
        return None

    def _ensure_connection_names(self) -> None:
        """
        Ensure objects with this models have no hanging connections.
        """
        from .object import Object
        from .objectconnection import ObjectConnection

        # Get affected objects
        obj_ids = {
            doc["_id"] for doc in Object._get_collection().find({"model": self.id}, {"_id": 1})
        }
        if not obj_ids:
            return  # No objects

        # Find affected connections
        to_prune_connections = set()
        cable_candidates = set()
        valid_names = {c.name for c in self.connections}
        for oc in ObjectConnection._get_collection().find(
            {
                "connection": {
                    "$elemMatch": {
                        "object": {"$in": list(obj_ids)},
                        "name": {"$nin": list(valid_names)},
                    }
                }
            }
        ):
            conn_id = oc["_id"]
            conns = oc.get("connection")
            if len(conns) == 1:
                to_prune_connections.add(conn_id)
                continue
            if len(conns) > 2:
                conns = [
                    cc for cc in conns if cc["object"] not in obj_ids or cc["name"] in valid_names
                ]
                if len(conns) > 1:
                    ...  # @todo: Update connections
                else:
                    to_prune_connections.add(conn_id)
                continue
            # Connection is broken
            to_prune_connections.add(conn_id)
            # Potencial cables
            cable_candidates.add(next(cc["object"] for cc in conns if cc["object"] not in obj_ids))
        # Process cables
        if cable_candidates:
            to_prune_objects = {
                obj.id
                for obj in Object.objects.filter(id__in=list(cable_candidates))
                if obj.is_wire
            }
            if to_prune_objects:
                to_prune_connections.update(
                    doc["_id"]
                    for doc in ObjectConnection._get_collection().find(
                        {"connection.object": {"$in": list(to_prune_objects)}}, {"_id": 1}
                    )
                )
                Object._get_collection().delete_many({"_id": {"$in": list(to_prune_objects)}})
        if to_prune_connections:
            ObjectConnection._get_collection().delete_many(
                {"_id": {"$in": list(to_prune_connections)}}
            )

    def get_default_mode(self) -> str | None:
        """
        Get default mode for model.

        Returns:
            Mode name if present, or None.
        """
        if self.modes:
            for mi in self.modes:
                if mi.is_default:
                    return mi.name
        return None

    def is_linecard(self) -> bool:
        """Check if model is linecard."""
        return self.cr_context == "LINECARD"

    def is_xcvr(self) -> bool:
        """Check if model is transceiver."""
        return self.cr_context == "XCVR"

    def get_xcvr_port_type(self) -> XcvrPortType:
        """Get XCVR port type for transceiver."""
        n_lc = 0
        n_sc = 0
        for c in self.connections:
            if not c.type:
                continue
            if c.type.is_lc():
                n_lc += 1
            elif c.type.is_sc():
                n_sc += 1
        if n_lc == 2:
            return XcvrPortType.LC
        if n_lc == 1:
            return XcvrPortType.LC_BIDI
        if n_sc == 2:
            return XcvrPortType.SC
        if n_sc == 1:
            return XcvrPortType.SC_BIDI
        return XcvrPortType.OTHER


class ModelConnectionsCache(ModelIdMixin, Document):
    meta = {
        "collection": "objectconnectionscache",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["model", ("type", "gender")],
    }
    _model_id = "inv.ModelConnectionsCache"
    # Connection type
    type = ObjectIdField()
    gender = StringField(choices=["s", "m", "f"])
    model = ObjectIdField()
    name = StringField()

    @classmethod
    def rebuild(cls) -> None:
        """
        Rebuild cache
        """
        nc = []
        for m in ObjectModel.objects.all():
            nc.extend(
                {"type": c.type.id, "gender": c.gender, "model": m.id, "name": c.name}
                for c in m.connections
            )
        collection = ModelConnectionsCache._get_collection()
        collection.drop()
        if nc:
            collection.insert(nc)

    @classmethod
    def update_for_model(cls, model: ObjectModel) -> None:
        """
        Update connection cache for object model
        Args:
            model: ObjectModel instance
        """
        cache = {}
        collection = ModelConnectionsCache._get_collection()
        for cc in ModelConnectionsCache.objects.filter(model=model.id):
            cache[(cc.type, cc.gender, cc.model, cc.name)] = cc.id
        bulk = []
        for c in model.connections:
            k = (c.type.id, c.gender, model.id, c.name)
            if k in cache:
                del cache[k]
                continue
            bulk.append(
                InsertOne(
                    {"type": c.type.id, "gender": c.gender, "model": model.id, "name": c.name}
                )
            )
        if cache:
            bulk += [DeleteOne({"_id": x}) for x in cache.values()]
        if bulk:
            collection.bulk_write(bulk)
