# ----------------------------------------------------------------------
# Scope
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
    StringField,
)

# NOC modules
from noc.core.models.cfgactioncommands import ScopeConfig


class Scope(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}

    scope = StringField()
    command = StringField()
    enter_scope = BooleanField(default=False)
    exit_command = StringField()

    def __str__(self) -> str:
        return f"{self.scope} - {self.command}"

    @property
    def json_data(self) -> dict[str, Any]:
        r = {"scope": self.scope, "enter_scope": self.enter_scope, "command": self.command}
        if self.exit_command:
            r["exit_command"] = self.exit_command
        return r

    @property
    def config(self) -> ScopeConfig:
        return ScopeConfig(
            name=self.scope,
            value="",
            command=self.command,
            enter=self.enter_scope,
            # exit_command=self.exit_command,
        )
