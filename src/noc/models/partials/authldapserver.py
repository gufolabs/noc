# ---------------------------------------------------------------------
# AuthLDAPServer
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import BooleanField, IntField, StringField


class AuthLDAPServer(EmbeddedDocument):
    name = StringField()
    is_active = BooleanField()
    address = StringField()
    port = IntField()
    use_tls = BooleanField()
    connect_timeout = IntField(default=5, min_value=0)

    def __str__(self) -> str:
        return str(self.name or self.address)
