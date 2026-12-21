# ---------------------------------------------------------------------
# ObjectModel model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine import signals
from mongoengine.document import Document
from mongoengine.fields import DateTimeField, FileField, IntField, ObjectIdField, StringField

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin

from .object import Object


class ObjectFile(ModelIdMixin, Document):
    """
    Inventory object
    """

    meta = {
        "collection": "objectfiles",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["object"],
    }
    _model_id = "inv.ObjectFile"

    object = ObjectIdField()
    name = StringField()
    file = FileField()
    ts = DateTimeField()
    description = StringField()
    size = IntField()
    mime_type = StringField()

    def __str__(self) -> str:
        return self.name or str(self.id)

    def delete_file(self) -> None:
        if self.file:
            self.file.delete()

    @classmethod
    def delete_files(cls, sender, document, target=None) -> None:
        for o in ObjectFile.objects.filter(object=document.id):
            o.delete_file()
            o.delete()

    @classmethod
    def on_delete(cls, sender, document, target=None) -> None:
        document.delete_file()


signals.pre_delete.connect(ObjectFile.delete_files, sender=Object)
signals.pre_delete.connect(ObjectFile.on_delete, sender=ObjectFile)
