# ----------------------------------------------------------------------
# MessageRoute
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports

# Python modules
import threading
from collections.abc import Iterator

# Third-party modules
from bson import ObjectId
from mongoengine.document import Document
from mongoengine.errors import ValidationError
from mongoengine.fields import (
    BooleanField,
    EmbeddedDocumentListField,
    EnumField,
    IntField,
    StringField,
)

# NOC modules
from noc.config import config
from noc.core.change.decorator import change
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField
from noc.core.mx import MessageType

from .handler import Handler
from .notificationgroup import NotificationGroup
from .partials.headermatch import HeaderMatch  # noqa: F401
from .partials.mraheader import MRAHeader  # noqa: F401
from .partials.mrmatch import MRMatch  # noqa: F401
from .template import Template

id_lock = threading.Lock()


@change
class MessageRoute(ModelIdMixin, DocumentByIdMixin, Document):
    meta = {"collection": "messageroutes", "strict": False, "auto_create_index": False}
    _model_id = "main.MessageRoute"

    name = StringField(unique=True, required=True)
    is_active = BooleanField(default=True)
    description = StringField()
    order = IntField(default=0)
    # Message-Type header value
    type: MessageType = EnumField(MessageType, required=True)
    # Match message headers
    match = EmbeddedDocumentListField(MRMatch)
    telemetry_sample = IntField()
    # Message transmuting handler
    transmute_handler: Handler | None = PlainReferenceField(Handler)
    transmute_template: Template | None = ForeignKeyField(Template)
    # Message actions
    action: str = StringField(
        choices=[
            "drop",
            "dump",
            "stream",
            "notification",
            "job",
        ],
        default="notification",
    )
    register_notification_method = BooleanField(default=False)
    stream = StringField()
    notification_group: NotificationGroup | None = ForeignKeyField(NotificationGroup)
    render_template: Template | None = ForeignKeyField(Template)
    headers = EmbeddedDocumentListField(MRAHeader)

    def iter_changed_datastream(self, changed_fields=None) -> Iterator[tuple[str, ObjectId | None]]:
        if config.datastream.enable_cfgmxroute:
            yield "cfgmxroute", self.id

    def __str__(self) -> str:
        return self.name

    def clean(self) -> None:
        if self.type == MessageType.METRICS and self.action == "notification":
            raise ValidationError({"action": "For type 'metric' Notification is not allowed"})
        if self.action == "stream" and not self.stream:
            raise ValidationError({"stream": "For 'stream' action Stream must be set"})
        if self.register_notification_method and self.action != "stream":
            raise ValidationError(
                {
                    "action": "For 'register_notification_method' flag only Stream are allowed",
                }
            )
        if self.action == "notification" and not self.notification_group:
            raise ValidationError(
                {"notification_group": "For 'notification' action NotificationGroup must be set"}
            )
        super().clean()

    def get_route_config(self):
        """Return data for configured Router"""
        r = {
            "id": str(self.id),
            "name": self.name,
            "type": self.type,
            "order": self.order,
            "action": self.action,
            "telemetry_sample": self.telemetry_sample,
            "match": [],
        }
        if self.stream:
            r["stream"] = self.stream
        if self.type == MessageType.METRICS and self.action == "stream":
            r["action"] = "metrics"
        if self.action == "notification" and not self.register_notification_method:
            r["action"] = "message"
        if self.headers:
            r["headers"] = [{"header": m.header, "value": m.value} for m in self.headers or []]
        if self.notification_group:
            r["notification_group"] = str(self.notification_group.id)
        if self.render_template:
            r["render_template"] = str(self.render_template.id)
        if self.transmute_template:
            r["transmute_template"] = str(self.transmute_template.id)
        if self.transmute_handler:
            r["transmute_handler"] = str(self.transmute_handler.id)
        for match in self.match:
            r["match"].append(match.get_matcher())
        return r
