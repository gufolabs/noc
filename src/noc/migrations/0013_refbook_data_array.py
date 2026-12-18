# ----------------------------------------------------------------------
# refbook data array
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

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


class Migration(BaseMigration):
    """Recreate the RefBookData table with array-based values.

    Replace the RefBookData table with a new version that stores field values
    as a text array, and schedule the refbooks for re-download.
    """

    aliases = ["main.0010_refbook_data_array"]

    def migrate(self) -> None:
        self.db.delete_table("main_refbookdata")

        # Mock Models
        RefBook = self.db.mock_model(model_name="RefBook", db_table="main_refbook")

        # Model 'RefBookData'
        self.db.create_table(
            "main_refbookdata",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                (
                    "ref_book",
                    models.ForeignKey(RefBook, on_delete=models.CASCADE),
                ),
                ("value", TextArrayField()),
            ),
        )

        self.db.execute("UPDATE main_refbook SET next_update='now'")
