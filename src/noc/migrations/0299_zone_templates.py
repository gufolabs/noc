# ---------------------------------------------------------------------
# Initialize discovery templates
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration

NEW_ZONE_SUBJECT = "NOC: {{ name }} zone has been created"
NEW_ZONE_BODY = """New zone has been created: {{ name }}
===========[Zone Data]===========
{{ data }}
==========[End of Zone]==========
"""

ZONE_CHANGE_SUBJECT = "NOC: {{ name }} zone has been changed"
ZONE_CHANGE_BODY = """Zone has been changed: {{ name }}
=============[Diff]=============
{{ diff }}
==========[End of Diff]==========
"""


class Migration(BaseMigration):
    """Create the DNS zone system templates.

    Create the system templates for DNS zone creation and change notifications.
    """

    aliases = ["dns.0031_zone_templates"]

    def migrate(self) -> None:
        for tn, description, subject, body in [
            ("dns.zone.new", "New DNS zone", NEW_ZONE_SUBJECT, NEW_ZONE_BODY),
            ("dns.zone.change", "DNS zone change", ZONE_CHANGE_SUBJECT, ZONE_CHANGE_BODY),
        ]:
            self.db.execute(
                "INSERT INTO main_template(name, subject, body) VALUES(%s, %s, %s)",
                [tn, subject, body],
            )
            self.db.execute(
                """
                INSERT INTO main_systemtemplate(name, description, template_id)
                SELECT %s, %s, id
                FROM main_template
                WHERE name=%s
            """,
                [tn, description, tn],
            )
