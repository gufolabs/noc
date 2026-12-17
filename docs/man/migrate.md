# migrate


## Name
migrate - Applies database schema and data migrations.

## Synopsis
./noc migrate

## Description
`migrate` walks the flat migrations catalog (`src/noc/migrations`) in global
numbering order and applies every migration that has not been applied yet.

Migration history is stored in the `migrations` collection of the NOC
database. On first run the legacy `south_migrationhistory` table (if present)
is converted into the new history.

A migration is a Python file named `NNNN_name.py` containing a
`Migration(BaseMigration)` class with a `migrate()` method. The applied-check
takes both the file name and the class `aliases` into account, so renamed or
consolidated migrations are not applied twice.

Numbering convention: repository migrations use sub-9000 numbers, custom
(site) migrations use 9000+ numbers. A custom file with the exact same file
name as a repository migration shadows it. `migrate` logs a warning when the
convention is violated.

To add a repository migration, create `src/noc/migrations/NNNN_name.py`
where `NNNN` is the next free number after the highest existing one.

Custom migrations are described in [Custom](../custom/index.md#migrations).

## Examples
Apply all pending migrations:

```
./noc migrate
```

## See also
- [Custom](../custom/index.md)
