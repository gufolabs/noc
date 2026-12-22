# ----------------------------------------------------------------------
# DiagnosticSettings
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    EnumField,
    ListField,
    ReferenceField,
    StringField,
)

# NOC modules
from noc.core.diagnostic.types import CtxItem, DiagnosticConfig
from noc.models.alarmclass import AlarmClass
from noc.models.handler import Handler
from noc.models.types.servicestatus import Status


class DiagnosticSettings(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}

    diagnostic: str = StringField(required=True)
    # from_instance_checks
    show_in_display = BooleanField(default=True)
    state_policy = StringField(choices=["ALL", "ANY"], default="ANY")
    # check_handler
    handler: Handler = ReferenceField(Handler, required=False)
    instance_checks = BooleanField(default=False)
    ctx: str = ListField(StringField(required=True))
    alarm_class: AlarmClass | None = ReferenceField(AlarmClass, required=False)
    alarm_subject: str = StringField(max_length=256, required=False)
    # For instance ?
    failed_status = EnumField(Status, required=False)

    def clean(self) -> None:
        super().clean()
        if self.handler and not self.handler.allow_diagnostics_checks:
            msg = "Only Diagnostic Checks handler allowed"
            raise ValueError(msg)
        # Validate Ctx
        if self.ctx:
            for c in self.ctx:
                CtxItem.from_string(c)

    def get_config(self, checks=None) -> DiagnosticConfig:
        return DiagnosticConfig(
            diagnostic=self.diagnostic,
            show_in_display=self.show_in_display,
            state_policy=self.state_policy,
            diagnostic_handler=self.handler.handler if self.handler else None,
            diagnostic_ctx=[CtxItem.from_string(c) for c in self.ctx or []],
            check_discovery_policy="L",
        )
