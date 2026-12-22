# ---------------------------------------------------------------------
# Alarm Job
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from collections.abc import Iterable

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import (
    BinaryField,
    BooleanField,
    DateTimeField,
    DictField,
    EmbeddedDocumentListField,
    EnumField,
    FloatField,
    IntField,
    ListField,
    LongField,
    ObjectIdField,
    StringField,
)

# NOC modules
# NOC models
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.models.partials.actionlog import ActionLog  # noqa: F401
from noc.models.partials.alarmitem import AlarmItem  # noqa: F401
from noc.models.partials.alarmjob_groupitem import GroupItem  # noqa: F401
from noc.models.partials.serviceitem import ServiceItem  # noqa: F401
from noc.models.types.alarmjob_jobstatus import JobStatus  # noqa: F401

from .servicesummary import ObjectSummaryItem, SummaryItem

# Already escalated doc


# Already escalated doc


class AlarmJob(ModelIdMixin, Document):
    """
    Pipeline job.

    Attributes:
        name: Name, when parent is not empty, must be unique
            within parent.
        description: Optional description.
        status: See JobStatus for values.
        created_at: Creation timestamp.
        started_at: A timestamp when the job is entered Running state.
        completed_at: A timestamp when the job is leaved Runnig state.
    """

    meta = {
        "collection": "alarmjobs",
        "strict": False,
        "auto_create_index": False,
        "indexes": [
            {"fields": ["expires"], "expireAfterSeconds": 0},
        ],
    }
    _model_id = "fm.AlarmJob"
    name = StringField(required=True)
    description = StringField()
    # labels = ListField(StringField())
    # effective_labels = ListField(StringField())
    status = EnumField(JobStatus, default=JobStatus.WAITING, required=True)
    escalation_profile = ObjectIdField(required=False)
    # Start escalation timestamp
    created_at = DateTimeField(required=True)
    started_at = DateTimeField(required=False)
    completed_at = DateTimeField(required=False)
    # Escalation context
    ctx_id: int = LongField(required=False)  # Ctx
    telemetry_sample: int = FloatField(default=0)
    end_condition: str = StringField()
    maintenance_policy: str = StringField()
    # Document options
    items = EmbeddedDocumentListField(AlarmItem)
    actions = EmbeddedDocumentListField(ActionLog)
    # List of group references, if any
    tt_docs = DictField()
    is_dirty = BooleanField(default=True)
    groups = ListField(BinaryField())
    max_repeats: int = IntField(default=0)
    repeat_delay: int = IntField(default=60)
    affected_services = EmbeddedDocumentListField(ServiceItem)
    affected_maintenances = ListField(ObjectIdField())
    # Escalation summary
    severity: int = IntField(min_value=0)
    # subject: Optional[str] = StringField(required=False)
    total_objects = EmbeddedDocumentListField(ObjectSummaryItem)
    total_services = EmbeddedDocumentListField(SummaryItem)
    total_subscribers = EmbeddedDocumentListField(SummaryItem)
    expires = DateTimeField(required=False)

    def __str__(self) -> str:
        return f"{self.name}::{self.status}"

    @classmethod
    def iter_last_for_entities(cls, entities: Iterable[str]) -> Iterable[AlarmJob]:
        """
        Iterate last jobs for entities.

        Args:
            entities: Iterable of entity strings.

        Returns:
            Yield last jobs for entitites.
        """
        ids = [
            x["_id"]
            for x in cls._get_collection().aggregate(
                [
                    # Filter entities
                    {"$match": {"entity": {"$in": list(entities)}}},
                    {
                        "$sort": {"entity": 1, "_id": -1},
                    },
                    {"$group": {"_id": "$entity", "max_id": {"$first": "$_id"}}},
                    {"$project": {"_id": "$max_id"}},
                ]
            )
        ]
        yield from cls.objects.filter(id__in=ids)
