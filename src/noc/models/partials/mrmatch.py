# ----------------------------------------------------------------------
# MRMatch
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    EmbeddedDocumentListField,
    ListField,
    StringField,
)

# NOC modules
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField, PlainReferenceListField
from noc.core.mx import MessageMeta
from noc.models.administrativedomain import AdministrativeDomain
from noc.models.label import Label
from noc.models.partials.headermatch import HeaderMatch
from noc.models.remotesystem import RemoteSystem
from noc.models.resourcegroup import ResourceGroup


class MRMatch(EmbeddedDocument):
    labels = ListField(StringField())
    exclude_labels = ListField(StringField())
    resource_groups = PlainReferenceListField(ResourceGroup)
    administrative_domain = ForeignKeyField(AdministrativeDomain)
    headers_match = EmbeddedDocumentListField(HeaderMatch)
    remote_system = PlainReferenceField(RemoteSystem)

    def __str__(self):
        return f"{', '.join(self.labels)}, {self.administrative_domain or ''}"

    def get_labels(self):
        return list(Label.objects.filter(name__in=self.labels))

    def get_matcher(self) -> dict[str, Any]:
        """"""
        return {
            MessageMeta.LABELS.value: list(self.labels),
            "exclude_labels": list(self.exclude_labels),
            MessageMeta.ADM_DOMAIN.value: (
                AdministrativeDomain.get_nested_ids(self.administrative_domain)
                if self.administrative_domain
                else None
            ),
            MessageMeta.GROUPS.value: [str(g.id) for g in self.resource_groups or []],
            MessageMeta.REMOTE_SYSTEMS.value: (
                [str(self.remote_system.id)] if self.remote_system else []
            ),
            "headers": [
                {"header": m.header, "op": m.op, "value": m.value} for m in self.headers_match or []
            ],
        }
