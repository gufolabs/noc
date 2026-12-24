# Custom

NOC provides extensive capabilities for extending the system's functionality by adding custom code. This allows you to modify the system's behavior within broad limits and compensate for any missing features.

## List of Supported Extensions

The following extensions are supported for the system:

* `bi` - Models for `BI` (Business Intelligence).
* `cmibs` - `CMIBs` (Custom MIBs) files.
* `commands` - Command tools.
* `collections` - Collections.
* `geocoder` - GIS geocoders for external systems.
* `etl` - Data synchronization adapters with external systems [ETL](../etl/index.md).
    * `extractors` - ETL adapters for external systems.
    * `loader` - Custom loaders.
    * `portmappers` - Adapters for mapping interfaces with external systems.
* `handlers` - Directory with handlers [Handlers](../handlers-reference/index.md).
* `migrations` - Custom migrations [Migrations](#migrations).
* `models` - Application models [Models](#models).
* `sa` - Interaction with devices.
    * `profiles` - SA (Service Activation) profiles [SA Profile](../profiles-reference/index.md).
    * `interfaces` - SA interfaces [SA Interface](../concepts/sa-profile/index.md#SA-Interfaces).
* `services` - System service extensions.
    * `web` - Custom web applications and cards [Web service](../services-reference/web.md), [Card](../card/index.md).
    * `nbi` - NBI (Northbound Interface) API endpoint [NBI](../nbi-api-reference/index.md).
* `templates` - `Jinja` templates for various parts of the system.
    * `ddash` - Templates for `PM` (Performance Monitoring) metric graphs.
* `tt` - Adapters for trouble ticket escalation systems (`TroubleTicket`).

## Custom Structure

Extensions are stored separately from the main code and are dynamically loaded by the system at startup. The main requirement is that an extension should occupy a specific place in the file system structure. The root directory for the extension is set through the `custom_path` setting in the `path` section of the global configuration [Custom Path](../config-reference/path.md#custom_path). This setting is made during system installation in the `Tower`. By default, it is located at `/opt/noc_custom`, and the structure looks as follows:

```
.
├── bi
│   └── models
├── cmibs
├── collections
│   ├── fm.alarmclasses
│   └── sa.profiles
├── commands
├── core
│   └── geocoder
├── etl
│   ├── bi
│   ├── extractors
│   ├── loader
│   └── portmappers
├── handlers
│   ├── alarms
├── lib
│   └── app
├── migrations
├── models
├── sa
│   └── interfaces
├── adapters
├── services
│   ├── nbi
│   └── web
│       └── cards
│           └── templates
├── templates
│   └── ddash
└── tt

```

<!-- prettier-ignore -->
!!! note

    To apply changes in the custom code, it is essential to restart the process (or the entire NOC).

## Migrations

Custom code can extend the flat migrations catalog with its own migrations. `./noc migrate` applies them in the same run, after all repository migrations.

### Numbering Convention

* Repository migrations use numbers `0001`–`8999`.
* Custom migrations use numbers `9000` and above.
* A custom file with the exact same file name as a repository migration **shadows** it — the repository version is skipped. Use this to replace a repository migration while it is still in development.

### Writing a Custom Migration

Create `<custom_path>/migrations/9001_my_change.py`:

```python
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    def migrate(self) -> None: ...
```

A migration is applied exactly once; the history is tracked by file name in the `migrations` collection of the NOC database. There is no reverse operation — to undo a migration, write another one.

`./noc migrate` logs a warning when the numbering convention is violated: a custom file with a sub-9000 number that does not shadow a repository file, or a repository file with a 9000+ number.

See also the [migrate](../man/migrate.md) command reference.

## Models

Custom application models are stored flat: one model per module at `<custom_path>/models/<stem>.py`, following the same conventions as repository models (see [Writing NOC Models](../writing-model-howto/index.md)).

* A custom file whose stem matches a repository model's stem **shadows** that model — your class is used everywhere the repository model is. Use this to extend or replace a repository model's behavior.
* A stem with no repository match is **additive** — it registers a new model.

Declare the persistent `_model_id` in the class: a shadowing model keeps the id of the model it shadows; an additive model declares its own id in the `<app>.<Class>` form. The model registry is populated from the package automatically, so there is no registry file to update (shadowing `noc/models.py` with a copy of the registry is no longer needed).
