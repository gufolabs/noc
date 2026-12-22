# ----------------------------------------------------------------------
# InteractionSetting
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
)


class InteractionSetting(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}
    enable = BooleanField(default=True)
    # raise_alarm = BooleanField(default=True)

    def json_data(self) -> dict[str, Any]:
        return {"enable": self.enable}
