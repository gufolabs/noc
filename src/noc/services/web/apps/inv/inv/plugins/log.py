# ---------------------------------------------------------------------
# inv.inv log plugin
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from django.http import HttpRequest

from .base import InvPlugin


class LogPlugin(InvPlugin):
    name = "log"
    js = "NOC.inv.inv.plugins.log.LogPanel"

    def get_data(self, request: HttpRequest, object) -> dict[str, Any]:
        return {
            "id": str(object.id),
            "name": object.name,
            "model": object.model.name,
            "log": [
                {
                    "ts": x.ts.isoformat(),
                    "user": x.user,
                    "system": x.system,
                    "managed_object": x.managed_object,
                    "op": x.op,
                    "message": x.message,
                }
                for x in object.get_log()
            ],
        }
