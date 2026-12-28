# ---------------------------------------------------------------------
# IRE-Polus.Horizon.set_param
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
import orjson

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import (
    IntParameter,
    StringParameter,
)
from noc.core.script.base import BaseScript
from noc.core.script.error import ScriptError
from noc.core.script.http.base import HTTPError


class ISetParam(BaseInterface):
    """Set a device parameter via REST API."""

    chassis = IntParameter(default=1)
    card = IntParameter(required=True)
    name = StringParameter(required=True)
    value = StringParameter()
    returns = None


class Script(BaseScript):
    name = "IRE-Polus.Horizon.set_param"
    interface = ISetParam

    def execute_cli(self, chassis=None, card=None, name=None, value=None, **kwargs: Any) -> None:
        req_data = {
            "crateId": chassis,
            "slotNumber": card,
            "name": name,
            "value": value,
        }

        try:
            self.http.post(
                "/api/devices/params/set",
                orjson.dumps(req_data),
                headers={"Content-Type": b"application/json"},
                json=True,
            )
        except HTTPError as e:
            self.logger.warning(
                "Error core %s received while set_param. Message is |%s|", e.code, e
            )
            msg = f"Error code {e.code} received while set_param. Message is |{e}|"
            raise ScriptError(msg) from e
