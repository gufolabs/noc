# ---------------------------------------------------------------------
# MIBAlias model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from pathlib import Path

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import StringField, UUIDField

# NOC modules
from noc.core.collection.config import CollectionConfig
from noc.core.model.mixins.collection import CollectionMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.path import safe_json_path
from noc.core.prettyjson import to_json


class MIBAlias(ModelIdMixin, CollectionMixin, Document):
    """
    MIB Aliases
    """

    meta = {
        "collection": "mibaliases",
        "strict": False,
        "auto_create_index": False,
    }
    _model_id = "fm.MIBAlias"

    _json_collection = CollectionConfig(
        name="fm.mibaliases",
        unique_fields=["rewrite_mib"],
    )

    rewrite_mib = StringField(unique=True)
    to_mib = StringField()
    uuid = UUIDField(binary=True)

    # Lookup cache
    cache = None

    def __str__(self) -> str:
        return f"{self.rewrite_mib} -> {self.to_mib}"

    @classmethod
    def rewrite(cls, name):
        """
        Rewrite OID with alias if any
        """
        if cls.cache is None:
            # Initialize cache
            cls.cache = {a.rewrite_mib: a.to_mib for a in cls.objects.all()}
        # Lookup
        if "::" in name:
            mib, rest = name.split("::", 1)
            return f"{cls.cache.get(mib, mib)}::{rest}"
        return cls.cache.get(name, name)

    def get_json_path(self) -> Path:
        return safe_json_path(self.rewrite_mib or "")

    def to_json(self) -> str:
        return to_json(
            {
                "$collection": self._json_collection.name,
                "rewrite_mib": self.rewrite_mib,
                "to_mib": self.to_mib,
                "uuid": self.uuid,
            },
            order=["$collection", "rewrite_mib", "to_mib", "uuid"],
        )
