# ----------------------------------------------------------------------
# ModelProtection Profile
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from collections import defaultdict
from threading import Lock

# Third-party modules
import cachetools
from mongoengine.document import Document
from mongoengine.errors import ValidationError
from mongoengine.fields import EmbeddedDocumentListField, StringField
from mongoengine.queryset.visitor import Q

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyListField
from noc.models import get_model
from noc.models.partials.fieldaccess import FieldAccess  # noqa: F401
from noc.models.types.modelprotectionprofile_consts import (
    FIELD_PERMISSIONS,  # noqa: F401
    MFAL_DISABLE,  # noqa: F401
    MFAL_HIDDEN,  # noqa: F401
    MFAL_RO,  # noqa: F401
    MFDAL_MODIFY,  # noqa: F401
)

from .group import Group

MFAL_NONE = -1

perm_lock = Lock()


def check_model(model_name) -> None:
    try:
        get_model(model_name)
    except AssertionError as e:
        raise ValidationError from e


class ModelProtectionProfile(ModelIdMixin, Document):
    meta = {
        "collection": "modelprotectionprofile",
        "strict": False,
        "auto_create_index": False,
    }
    _model_id = "aaa.ModelProtectionProfile"

    name = StringField(required=True)
    description = StringField()
    model = StringField(validation=check_model, required=True)
    field_access = EmbeddedDocumentListField(FieldAccess)
    groups = ForeignKeyListField(Group)

    _effective_perm_cache = cachetools.TTLCache(maxsize=100, ttl=3)

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if "field_access" in getattr(self, "_changed_fields", []):
            # Check unique
            processed = set()
            access = []
            for fa in self.field_access:
                # Deduplicate rights
                if fa.name and fa.name in processed:
                    continue
                if fa.name:
                    # Split User and Group rights
                    access.append(FieldAccess(name=fa.name, permission=fa.permission))
                    processed.add(fa.name)
                    continue
            self.field_access = access
        super().save()

    @classmethod
    @cachetools.cached(_effective_perm_cache, lock=perm_lock)
    def get_effective_permissions(cls, model_id, user):
        """
        Returns a set of effective user permissions,
        counting group and implied ones
        """
        if user.is_superuser:
            return {}
        perms = defaultdict(list)

        for mpp in ModelProtectionProfile.objects.filter(
            model=model_id, groups__in=user.groups.all()
        ):
            for fa in mpp.field_access:
                perms[fa.name].append(fa.permission)
        return {p: max(perms[p]) for p in perms}

    @classmethod
    def has_editable(cls, model_id, user, field):
        query = Q(model=model_id, groups__in=list(user.groups.all()))
        query &= Q(
            __raw__={"field_access": {"$elemMatch": {"name": field, "permission": {"$lt": 3}}}}
        )
        return not ModelProtectionProfile.objects.filter(query).first()
