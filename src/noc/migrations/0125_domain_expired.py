# ----------------------------------------------------------------------
# domain expired
# ----------------------------------------------------------------------
# Copyright (C) 2009-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Register the domain expiration notifications.

    Register the dns.domain_expired and dns.domain_expiration_warning system
    notifications if they are not defined yet.
    """

    aliases = ["dns.0018_domain_expired"]

    def migrate(self) -> None:
        if not self.db.execute(
            "SELECT COUNT(*) FROM main_systemnotification WHERE name=%s", ["dns.domain_expired"]
        )[0][0]:
            self.db.execute(
                "INSERT INTO main_systemnotification(name) VALUES(%s)", ["dns.domain_expired"]
            )
        if not self.db.execute(
            "SELECT COUNT(*) FROM main_systemnotification WHERE name=%s",
            ["dns.domain_expiration_warning"],
        )[0][0]:
            self.db.execute(
                "INSERT INTO main_systemnotification(name) VALUES(%s)",
                ["dns.domain_expiration_warning"],
            )
