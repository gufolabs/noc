# ---------------------------------------------------------------------
# ActionItem
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    EnumField,
    ListField,
    StringField,
)

# NOC modules
from noc.core.mongo.fields import PlainReferenceField
from noc.models.action import Action
from noc.models.handler import Handler
from noc.models.types.cfgactions import ActionType


class ActionItem(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}

    action: ActionType = EnumField(ActionType, required=True)
    commands: Action = PlainReferenceField(Action)
    run: str = StringField(
        choices=[
            ("A", "Always"),
            ("F", "Prev Failed"),
            ("S", "Prev Success"),
            # ("L", "All Success")
            # ("P", "Partially") Move to Affected ?
        ],
        default="A",
    )
    handler: Handler = PlainReferenceField(Handler, required=False)
    # End Commands Run
    allow_fail: bool = BooleanField(default=True)
    is_fatal: bool = BooleanField(default=False)
    # repeat: bool = BooleanField(default=True)
    # RollBack policy
    # End, Wait, Rollback
    cancel_command = BooleanField(default=False)
    # Ctx
    context = ListField(StringField())
    # transmute Ctx
    expand_domain_ctx = BooleanField(default=False)
    # Apply over Topology
    over_topology = BooleanField(default=False)

    @property
    def json_data(self) -> dict[str, Any]:
        r = {
            "action": self.action.value,
            "run": self.run,
            "allow_fail": self.allow_fail,
            "cancel_command": self.cancel_command,
        }
        if self.context:
            r["context"] = list(self.context)
        if self.commands:
            r["commands__name"] = self.commands.name
        # if self.interaction_audit:
        #    r["interaction_audit"] = self.interaction_audit.value
        if self.handler:
            r["handler__name"] = list(self.handler.name)
        return r

    def get_context(self) -> dict[str, str]:
        """"""
        r = {}
        for c in self.context:
            key, *value = c.split(":")
            if value:
                r[key] = value[0]
        return r

    def get_config(self, **kwargs) -> dict[str, Any]:
        """Get Action config from Ctx"""
        key, args = None, {}
        match self.action:
            case ActionType.ACTION_COMMAND:
                key = self.commands.name
            case ActionType.FIRE_WF_EVENT:
                key = ""
            case ActionType.HANDLER:
                key = self.handler.handler
            case ActionType.RUN_DISCOVERY:
                key = ""
                # if self.interaction_audit:
                #    args = {"audit": self.interaction_audit}
        if key is not None:
            return {"action": self.action.value, "key": key, "cfg": args}
        return {}
