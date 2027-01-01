# ----------------------------------------------------------------------
# ThresholdProfile model
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports

# Python modules
from pathlib import Path

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import (
    EmbeddedDocumentListField,
    IntField,
    StringField,
    UUIDField,
)

# NOC modules
from noc.core.collection.config import CollectionConfig
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.collection import CollectionMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import PlainReferenceField
from noc.core.path import safe_json_path
from noc.core.prettyjson import to_json
from noc.core.window import get_window_function, wf_choices

from .handler import Handler
from .partials.thresholdprofile_thresholdconfig import ThresholdConfig  # noqa: F401


# @todo: on_delete_check for ManagedObjectProfile
@on_delete_check(
    check=[
        ("inv.InterfaceProfile", "metrics__threshold_profile"),
    ]
)
class ThresholdProfile(ModelIdMixin, DocumentByIdMixin, CollectionMixin, Document):
    meta = {
        "collection": "thresholdprofiles",
        "strict": False,
        "auto_create_index": False,
    }
    _model_id = "pm.ThresholdProfile"

    _json_collection = CollectionConfig(
        name="pm.thresholdprofiles",
        unique_fields=["uuid", "name"],
    )

    name = StringField(unique=True, required=True)
    # Global ID
    uuid = UUIDField(binary=True, unique=True)
    description = StringField()
    # Handler to filter and modify umbrella alarms
    umbrella_filter_handler: Handler | None = PlainReferenceField(Handler)
    # Window function settings
    # Window depth
    window_type = StringField(max_length=1, choices=[("m", "Measurements"), ("t", "Time")])  # ty: ignore[invalid-argument-type]
    # Window size. Depends on window type
    # * m - amount of measurements
    # * t - time in seconds
    window = IntField(default=1)
    # Window function
    # Accepts window as a list of [(timestamp, value)]
    # and window_config
    # and returns float value
    window_function = StringField(choices=wf_choices, default="last")
    # Window function configuration
    window_config = StringField()
    # Window preprocessor
    value_handler: Handler | None = PlainReferenceField(Handler)
    # thresholds config
    thresholds = EmbeddedDocumentListField(ThresholdConfig)

    def __str__(self) -> str:
        return self.name or str(self.uuid)

    def get_window_function(self):
        """
        Returns window funciton or None if invalid name given
        Returns:
            Callable or None
        """
        return get_window_function(self.window_function)

    def find_threshold(self, name):
        """
        Find Threshold Config by name
        Args:
            name: Threshold name
        Returns:
            ThresholdConfig or None
        """
        for cfg in self.thresholds:
            if cfg.name == name:
                return cfg
        return None

    def to_json(self) -> str:
        return to_json(
            {
                "name": self.name,
                "$collection": self._json_collection.name,
                "uuid": str(self.uuid),
                "description": self.description,
                "umbrella_filter_handler__handler": (
                    self.umbrella_filter_handler.handler if self.umbrella_filter_handler else None
                ),
                "window_type": self.window_type,
                "window": self.window,
                "window_function": self.window_function,
                "window_config": self.window_config,
                "value_handler__handler": self.value_handler.handler
                if self.value_handler
                else None,
                "thresholds": [thrh.to_json() for thrh in self.thresholds],
            },
            order=["name", "uuid", "thresholds"],
        )

    def get_json_path(self) -> Path:
        return safe_json_path(str(self.uuid))
