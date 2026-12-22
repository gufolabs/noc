# ---------------------------------------------------------------------
# SuggestAuthProfile
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument

# NOC modules
from noc.core.mongo.fields import ForeignKeyField
from noc.models.authprofile import AuthProfile


class SuggestAuthProfile(EmbeddedDocument):
    auth_profile: AuthProfile = ForeignKeyField(AuthProfile)
