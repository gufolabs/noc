# ---------------------------------------------------------------------
# ResourceState model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from contextlib import suppress

# Third-party modules
from django.db import models

# NOC modules
from noc.core.model.base import NOCModel
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin


@on_delete_check(check=[("main.ResourceState", "step_to")])
class ResourceState(ModelIdMixin, ModelByIdMixin, NOCModel):
    """
    Attributes:
        name: Name
    """

    class Meta:
        ordering = ["name"]
        app_label = "main"
        db_table = "resourcestate"

    _model_id = "main.ResourceState"

    name = models.CharField(max_length=32, unique=True)
    description = models.TextField(null=True, blank=True)
    # State is available for selection
    is_active = models.BooleanField(default=True)
    # Only one state may be marked as "default"
    is_default = models.BooleanField(default=False)
    # State can be assigned to new record
    is_starting = models.BooleanField(default=False)
    # Resource is allowed to be provisioned
    is_provisioned = models.BooleanField(default=True)
    # Automatically step to next state when
    # resource's allocated_till field expired
    step_to: ResourceState | None = models.ForeignKey(
        "self", blank=True, null=True, on_delete=models.CASCADE
    )

    def __str__(self) -> str:
        return str(self.name)

    def save(self, *args, **kwargs) -> None:
        """
        Reset default when necessary
        """
        if self.is_default:
            # Reset previous default
            with suppress(ResourceState.DoesNotExist):
                r = ResourceState.objects.get(is_default=True)
                if r.id != self.id:
                    r.is_default = False
                    r.save()
        super().save(*args, **kwargs)

    @classmethod
    def get_default(cls):
        return cls.objects.get(is_default=True)
