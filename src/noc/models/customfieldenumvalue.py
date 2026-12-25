# ---------------------------------------------------------------------
# CustomFieldEnumValue model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.model.base import NOCModel
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin

from .customfieldenumgroup import CustomFieldEnumGroup


class CustomFieldEnumValue(ModelIdMixin, ModelByIdMixin, NOCModel):
    """
    Enumeration groups values

    Attributes:
        is_active: Is Active
        key: Key
        value: Value
        enum_group: Enum Group
    """

    class Meta:
        db_table = "customfieldenumvalue"
        app_label = "main"
        unique_together = [("enum_group", "key")]

    _model_id = "main.CustomFieldEnumValue"

    enum_group: CustomFieldEnumGroup = models.ForeignKey(
        CustomFieldEnumGroup,
        related_name="enumvalue_set",
        on_delete=models.CASCADE,
    )
    is_active = models.BooleanField(default=True)
    key = models.CharField(max_length=256)
    value = models.CharField(max_length=256)

    def __str__(self) -> str:
        return f"{self.enum_group.name}@{self.key}:{self.value}"
