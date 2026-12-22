# ---------------------------------------------------------------------
# EventLog
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine import document, fields

# NOC modules
from noc.models.types.eventlog_consts import EVENT_STATE_CHOICES


class EventLog(document.EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}
    timestamp = fields.DateTimeField()
    from_status = fields.StringField(max_length=1, choices=EVENT_STATE_CHOICES, required=True)
    to_status = fields.StringField(max_length=1, choices=EVENT_STATE_CHOICES, required=True)
    message = fields.StringField()

    def __str__(self):
        return f"{self.timestamp} [{self.from_status} -> {self.to_status}]: {self.message}"
