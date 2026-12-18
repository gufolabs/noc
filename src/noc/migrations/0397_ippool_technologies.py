# ---------------------------------------------------------------------
# ippool technologies
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import cast

# Third-party modules
from django.db import models
from django.db.backends.base.base import BaseDatabaseWrapper

# NOC modules
from noc.core.migration.base import BaseMigration


class TextArrayField(models.Field):
    """Text array field

    Minimal PostgreSQL TEXT[] column type, declared locally so the
    historical migration does not depend on core model fields.
    """

    def db_type(self, connection: BaseDatabaseWrapper) -> str:
        return "TEXT[]"

    def get_default(self) -> str:
        if self.has_default():
            values = cast("list[str]", self.default)
            r = ['"{}"'.format(v.replace("\\", "\\\\").replace('"', '""')) for v in values]
            return f"{{{','.join(r)}}}"
        return ""


class Migration(BaseMigration):
    """Add the technologies array to IPv4 pools.

    Add the technologies array to IPv4 address pools, defaulting to IPoE.
    """

    aliases = ["ip.0030_ippool_technologies"]

    def migrate(self) -> None:
        self.db.add_column("ip_ippool", "technologies", TextArrayField(default=["IPoE"]))
