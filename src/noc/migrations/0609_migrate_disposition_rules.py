# ----------------------------------------------------------------------
# Empty migration: disposition rules stay on EventClass.
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Placeholder migration."""

    aliases = ["fm.0059_migrate_disposition_rules"]

    def migrate(self) -> None:
        pass
