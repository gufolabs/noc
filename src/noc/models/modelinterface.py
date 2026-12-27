# ---------------------------------------------------------------------
# ModelInterface model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports

# Python modules
from threading import Lock
from typing import Any, ClassVar

# Third-party modules
import cachetools
from mongoengine.document import Document
from mongoengine.fields import EmbeddedDocumentListField, StringField, UUIDField

# NOC modules
from noc.core.adapters.base import (
    BooleanParameter,
    FloatParameter,
    IntParameter,
    StringListParameter,
    StringParameter,
)
from noc.core.collection.config import CollectionConfig
from noc.core.copy import deep_copy
from noc.core.escape import json_escape as q
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.by_name.document import DocumentByNameMixin
from noc.core.model.mixins.collection import CollectionMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.inv.error import ModelDataError

from .partials.modelinterfaceattr import ModelInterfaceAttr  # noqa: F401
from .types.modelinterface_consts import A_TYPE  # noqa: F401

id_lock = Lock()


T_MAP = {
    "str": StringParameter(),
    "int": IntParameter(),
    "float": FloatParameter(),
    "bool": BooleanParameter(),
    "strlist": StringListParameter(),
}


class ModelInterface(
    ModelIdMixin, DocumentByNameMixin, DocumentByIdMixin, CollectionMixin, Document
):
    """
    Equipment vendor
    """

    _model_id = "inv.ModelInterface"

    _name_cache_ttl: ClassVar[int] = 10

    _id_cache_maxsize: ClassVar[int] = 100
    _id_cache_ttl: ClassVar[int] = 10

    meta = {
        "collection": "modelinterfaces",
        "strict": False,
        "auto_create_index": False,
    }

    _json_collection = CollectionConfig(
        name="inv.modelinterfaces",
        unique_fields=["uuid", "name"],
    )

    name = StringField(unique=True, required=True)
    description = StringField()
    attrs = EmbeddedDocumentListField(ModelInterfaceAttr)
    uuid = UUIDField(binary=True)

    _attr_cache = cachetools.TTLCache(1000, 10)

    def __str__(self) -> str:
        return self.name

    def get_attr(self, name: str) -> ModelInterfaceAttr | None:
        for a in self.attrs:
            if a.name == name:
                return a
        return None

    def to_json(self) -> str:
        ar = []
        for a in self.attrs:
            r = ["        {"]
            r.append(f'            "name": "{q(a.name)}",')
            r.append(f'            "type": "{q(a.type)}",')
            r.append(f'            "description": "{q(a.description)}",')
            r.append(f'            "required": {q(a.required)},')
            r.append(f'            "is_const": {q(a.is_const)}')
            r.append("        }")
            ar.append("\n".join(r))
        r = [
            "{",
            f'    "name": "{q(self.name)}",',
            f'    "$collection": "{self._json_collection.name}",',
            f'    "uuid": "{self.uuid!s}",',
            f'    "description": "{q(self.description)}",',
            '    "attrs": [',
            ",\n".join(ar),
            "    ]",
            "}",
        ]
        return "\n".join(r) + "\n"

    @classmethod
    def clean_data(cls, data: list[dict[str, str]]) -> list[dict[str, Any]]:
        """
        Convert types according to interface
        """
        r = []
        for item in data:
            item = deep_copy(item)
            interface = item["interface"]
            mi = ModelInterface.get_by_name(interface)
            if not mi:
                msg = f"Unknown interface '{interface}'"
                raise ModelDataError(msg)
            a = mi.get_attr(item["attr"])
            if a is None:
                msg = f"Unknown attribute '{item['attr']}'"
                raise ModelDataError(msg)
            vv = item["value"]
            if a.type == "strlist":
                if isinstance(vv, str):
                    vv = [vv]
                y = set()
                for x in vv:
                    y.update(x.split(","))
                vv = [x.strip() for x in sorted(y) if x.strip()]
            item["value"] = T_MAP[a.type].clean(vv)
            r.append(item)
        return r

    @classmethod
    @cachetools.cached(_attr_cache, lock=id_lock)
    def get_interface_attr(cls, interface: str, key: str) -> ModelInterfaceAttr:
        mi = ModelInterface.objects.filter(name=interface).first()
        if not mi:
            msg = f"Invalid interface '{interface}'"
            raise ModelDataError(msg)
        attr = mi.get_attr(key)
        if not attr:
            msg = f"Invalid attribute '{interface}.{key}'"
            raise ModelDataError(msg)
        return attr
