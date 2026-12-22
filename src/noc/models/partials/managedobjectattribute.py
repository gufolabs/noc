# ----------------------------------------------------------------------
# ManagedObjectAttribute
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db.models import CASCADE, CharField, ForeignKey

# NOC modules
from noc.core.cache.base import cache
from noc.core.model.base import NOCModel
from noc.core.model.decorator import on_save
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.models.managedobject import CREDENTIAL_CACHE_VERSION, ManagedObject


@on_save
class ManagedObjectAttribute(ModelIdMixin, NOCModel):
    """
    Attributes:
        key: Key
        value: Value
        managed_object: Managed Object
    """

    class Meta:
        db_table = "sa_managedobjectattribute"
        app_label = "sa"
        unique_together = [("managed_object", "key")]
        ordering = ["managed_object", "key"]

    _model_id = "sa.ManagedObjectAttribute"

    managed_object = ForeignKey(ManagedObject, on_delete=CASCADE)
    key = CharField(max_length=64)
    value = CharField(max_length=4096, blank=True, null=True)

    def __str__(self):
        return f"{self.managed_object}: {self.key}"

    def on_save(self) -> None:
        cache.delete(f"cred-{self.managed_object.id}", version=CREDENTIAL_CACHE_VERSION)
