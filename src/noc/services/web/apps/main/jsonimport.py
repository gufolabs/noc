# ---------------------------------------------------------------------
# main.jsonimport application
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
import orjson
from django.http import HttpRequest

# NOC modules
from noc.core.adapters.base import StringParameter
from noc.core.collection.base import Collection
from noc.core.i18n import t
from noc.services.web.base.extapplication import ExtApplication, api


class JSONImportApplication(ExtApplication):
    """
    main.jsonimport application
    """

    title = t("app-title-jsonimport")
    menu = [t("app-group-setup"), t("nav-jsonimport")]

    @api.post("^$", access="launch", validate={"json": StringParameter(required=True)})
    def api_import(self, request: HttpRequest, json) -> dict[str, Any]:
        try:
            jdata = orjson.loads(json)
        except Exception as e:
            return {"status": False, "error": f"Invalid JSON: {e}"}
        try:
            if isinstance(jdata, list):
                for d in jdata:
                    Collection.install(d)
                    c: Collection = Collection.get_by_name(d["$collection"])
                    c.update_item(d)
            else:
                Collection.install(jdata)
                c = Collection.get_by_name(jdata["$collection"])
                c.update_item(jdata)
        except ValueError as e:
            return {"status": False, "error": str(e)}
        return {"status": True}
