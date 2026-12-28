# ----------------------------------------------------------------------
# Container loader
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import datetime as dt
from typing import Any

# NOC modules
from noc.models.object import Object as ObjectM
from noc.models.objectmodel import ObjectModel

from ..models.object import Object
from .base import BaseLoader

LOST_AND_FOUND_UUID = "b0fae773-b214-4edf-be35-3468b53b03f2"


def clean_model(name):
    r = ObjectModel.get_by_name(name)
    if not r:
        msg = f"Model {name} not found"
        raise ValueError(msg)
    return r


class ObjectLoader(BaseLoader):
    """
    Inventory object loader
    """

    name = "object"
    model = ObjectM
    data_model = Object
    fields = [
        "id",
        "name",
        "model",
        "data",
        "container",
    ]

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        # @todo check None model
        self.clean_map["model"] = clean_model
        self.l_f_m = ObjectModel.objects.get(uuid=LOST_AND_FOUND_UUID)

    def merge_data(self, o: ObjectM, data: list[dict[str, Any]]) -> None:
        # @todo add test to merge_data
        r = {(attr.interface, attr.attr, attr.scope): attr.value for attr in o.data if attr.scope}
        self.logger.debug("Merge data object: %s, Data: %s", o.data, data)
        for d in data:
            k = (d["interface"], d["attr"], d["scope"])
            if k in r and d["value"] == r[k]:
                r.pop(k)
                continue
            if k in r:
                self.logger.debug("[%s] Change data: %s", o, d)
                r.pop(k)
                o.set_data(
                    interface=d["interface"],
                    key=d["attr"],
                    value=d["value"],
                    scope=d.get("scope", self.system.name),
                )
            else:
                self.logger.debug("[%s] Set new: %s", o, d)
                o.set_data(
                    interface=d["interface"],
                    key=d["attr"],
                    value=d["value"],
                    scope=d.get("scope", self.system.name),
                )
        for d in r:
            self.logger.debug("[%s] Reset data: %s", o, d)
            o.reset_data(*d)

    def change_object(
        self,
        object_id: str,
        v: dict[str, Any],
        inc_changes: dict[str, dict[str, list]] | None = None,
        state: str | None = None,
        state_changed: dt.datetime | None = None,
        mappings: dict[Any, str] | None = None,
        **kwargs,
    ):
        self.logger.debug("Changed object: %s", v)
        # See: https://code.getnoc.com/noc/noc/merge_requests/49
        try:
            o: ObjectM = self.model.objects.get(pk=object_id)
        except self.model.DoesNotExist:
            self.logger.error("Cannot change %s:%s: Does not exists", self.name, object_id)
            return None
        if "name" in v and v["name"] != o.name:
            o.name = v["name"]
        if "model" in v and isinstance(v["model"], str):
            # Fix if model is name?
            v["model"] = ObjectModel.get_by_name(v["model"])
        if "model" in v and v["model"] is not None and v["model"].name != o.model.name:
            o.model = v["model"]
        parent = v.get("parent")
        if parent and (o.parent is None or parent != str(o.parent.id)):
            o.parent = parent
        if "data" not in v or not v["data"]:
            # reset only RemoteSystem Scope
            # o.data = []
            for item in o.data:
                if item.scope == self.system.name:
                    o.reset_data(interface=item.interface, key=item.attr, scope=self.system.name)
        elif v["data"]:
            self.merge_data(o, v["data"])
        o.save()
        return o
