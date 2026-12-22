# ----------------------------------------------------------------------
# PrefixFilterItem
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    StringField,
)

# NOC modules
from noc.core.mongo.fields import ForeignKeyField
from noc.models.prefixtable import PrefixTable
from noc.models.types.label_consts import PREFIXFILTER_LABEL_SCOPES


class PrefixFilterItem(EmbeddedDocument):
    prefix_table = ForeignKeyField(PrefixTable, required=True)
    condition = StringField(choices=["all", "any"])
    scope = StringField(choices=list(PREFIXFILTER_LABEL_SCOPES), required=True)
