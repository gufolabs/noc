# ----------------------------------------------------------------------
#  Path
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
import orjson

# NOC modules
from noc.config import config
from noc.core.topology.path import get_shortest_path
from noc.models.managedobject import ManagedObject

from .base import BaseCard


class PathCard(BaseCard):
    name = "path"
    default_template_name = "path"
    card_css = ["/ui/pkg/leaflet/leaflet.css", "/ui/card/css/path.css"]

    @property
    def card_js(self) -> list[str]:
        res = [
            "/ui/pkg/leaflet/leaflet.js",
        ]

        if config.gis.yandex_supported:
            res += [
                "/ui/pkg/leaflet/yapi.js",
                "/ui/pkg/leaflet/Yandex.js",
            ]

        res += [
            "/ui/common/map_layer_creator.js",
            "/ui/common/settings_loader.js",
            "/ui/card/js/path.js",
        ]

        return res

    def get_data(self):
        mo1, mo2 = self.id.split("-")
        mo1 = ManagedObject.get_by_id(int(mo1)) if mo1 else None
        mo2 = ManagedObject.get_by_id(int(mo2)) if mo2 else None
        if mo1 is None:
            s_path: list[ManagedObject] = []
        elif mo2 is None:
            s_path = [mo1]
        else:
            try:
                s_path = get_shortest_path(mo1, mo2)
            except ValueError:
                s_path = [mo1, mo2]

        path: list[dict[str, Any]] = []
        for mo in s_path:
            if not mo.x or not mo.y:
                continue
            if not path or mo.x != path[-1]["x"] or mo.y != path[-1]["y"]:
                path.append({"x": mo.x, "y": mo.y, "objects": [{"id": mo.id, "name": mo.name}]})
            else:
                path[-1]["objects"].append({"id": mo.id, "name": mo.name})
        return {"mo1": mo1, "mo2": mo2, "path": orjson.dumps(path).decode()}
