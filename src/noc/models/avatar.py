# ----------------------------------------------------------------------
# Avatar model
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import Document
from mongoengine.errors import ValidationError
from mongoengine.fields import BinaryField, IntField, StringField

# NOC modules
from noc.config import config
from noc.core.mime import ContentType
from noc.core.model.mixins.model_id.base import ModelIdMixin


def validate_content_type(value: int) -> None:
    # Check is valid content type
    try:
        ct = ContentType(value)
    except ValueError as e:
        raise ValidationError(str(e)) from e
    # Check content type is image
    if not ct.is_image:
        msg = "Image is required"
        raise ValidationError(msg)


class Avatar(ModelIdMixin, Document):
    meta = {"collection": "avatars", "strict": False, "auto_create_index": False}
    _model_id = "main.Avatar"

    user_id = StringField(primary_key=True)
    content_type = IntField(validation=validate_content_type)
    data = BinaryField(max_bytes=config.web.max_avatar_size)

    def __str__(self) -> str:
        return self.user_id

    def get_content_type(self) -> str | None:
        """
        Return content-type string
        """
        return ContentType(self.content_type).content_type
