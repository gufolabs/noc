# ----------------------------------------------------------------------
# ImageStore model
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import Document
from mongoengine.errors import ValidationError
from mongoengine.fields import BooleanField, FileField, IntField, StringField

# NOC modules
from noc.config import config
from noc.core.mime import ContentType
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin


def validate_content_type(value: int) -> None:
    # Check is valid content type
    try:
        ct = ContentType(value)
    except ValueError as e:
        raise ValidationError(str(e)) from e
    # Check content type image
    if not ct.is_image:
        msg = "Image is required"
        raise ValidationError(msg)


@on_delete_check(check=[("inv.ConfiguredMap", "background_image")])
class ImageStore(ModelIdMixin, DocumentByIdMixin, Document):
    meta = {"collection": "imagestore", "strict": False, "auto_create_index": False}
    _model_id = "main.ImageStore"

    name = StringField(unique=True, required=True)
    type = StringField(choices=["background"], default="background")
    is_hidden = BooleanField("Is Hidden", default=False)
    content_type = IntField(validation=validate_content_type)
    file = FileField(max_bytes=config.web.max_image_size, required=False)

    def __str__(self) -> str:
        return f"{self.type}: {self.name}"

    def get_content_type(self) -> str | None:
        """
        Return content-type string
        """
        if not self.content_type:
            return ""
        return ContentType(self.content_type).content_type
