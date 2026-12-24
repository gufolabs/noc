# ----------------------------------------------------------------------
# DashboardAccess
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import IntField

# NOC modules
from noc.core.mongo.fields import ForeignKeyField

from ..group import Group
from ..user import User

DAL_NONE = -1
DAL_RO = 0
DAL_MODIFY = 1
DAL_ADMIN = 2


class DashboardAccess(EmbeddedDocument):
    user = ForeignKeyField(User)
    group = ForeignKeyField(Group)
    level = IntField(choices=[(DAL_RO, "Read-only"), (DAL_MODIFY, "Modify"), (DAL_ADMIN, "Admin")])
