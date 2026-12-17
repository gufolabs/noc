# Writing NOC Migrations

Database schema and data changes in NOC are applied through migrations. A migration is a small Python script that runs exactly once per installation, in a fixed global order.

## Catalogs and Numbering

Migrations live in a flat catalog:

* Repository migrations: `src/noc/migrations/`, numbered `0001`–`8999`.
* Custom (site) migrations: `<custom_path>/migrations/`, numbered `9000` and above.

File names are `NNNN_name.py`, where `NNNN` is a global four-digit number. Numbers must be unique across both catalogs and must not have gaps in the repository catalog. `./noc migrate` logs a warning when the convention is violated.

## Structure

One file contains one `Migration` class with a `migrate()` method:

```python
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    def migrate(self) -> None:
        # Schema or data change goes here.
        pass
```

Inside `migrate()` you can use:

* `self.db` — Django ORM (Postgres).
* `self.mongo_db` — mongoengine database (NOC data).

There is no reverse operation: a migration is applied exactly once and its result is final. If a change has to be undone, write another migration.

## History and Aliases

Applied migrations are tracked by file name in the `migrations` collection of the NOC database. If a migration file is renamed or consolidated with others, keep the old name(s) in the class so already-applied history still matches and the migration is not applied twice:

```python
class Migration(BaseMigration):
    aliases = ["sa.0270_mo_glyphs", "sa.0271_mo_glyphs"]
```

## Applying Migrations

Run `./noc migrate`. It walks the catalog in numbering order, skips applied migrations, and records each applied one in the history.

## Custom Migrations

To add your own migrations without modifying the NOC sources, see [Custom Migrations](../custom/index.md#migrations).

## See Also

* [migrate](../man/migrate.md) — command reference.
