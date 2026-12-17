# ----------------------------------------------------------------------
# dnsserver and type
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Create the dns_dnsserver table.

    Create the dns_dnsserver table and the DNSZoneProfile.ns_servers many-to-
    many table.
    """

    aliases = ["dns.0005_dns_server_and_type"]

    def migrate(self) -> None:
        # Model 'DNSServer'
        self.db.create_table(
            "dns_dnsserver",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                ("name", models.CharField(max_length=64, unique=True)),
                (
                    "description",
                    models.CharField(max_length=128, blank=True, null=True),
                ),
                ("location", models.CharField(max_length=128, blank=True, null=True)),
            ),
        )
        # M2M field 'DNSZoneProfile.ns_servers'
        DNSZoneProfile = self.db.mock_model(
            model_name="DNSZoneProfile", db_table="dns_dnszoneprofile"
        )
        DNSServer = self.db.mock_model(model_name="DNSServer", db_table="dns_dnsserver")
        self.db.create_table(
            "dns_dnszoneprofile_ns_servers",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                (
                    "dnszoneprofile",
                    models.ForeignKey(DNSZoneProfile, null=False, on_delete=models.CASCADE),
                ),
                ("dnsserver", models.ForeignKey(DNSServer, null=False, on_delete=models.CASCADE)),
            ),
        )
