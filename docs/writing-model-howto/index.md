# Writing NOC Models

NOC data models live in a single flat package, `src/noc/models/`. One module holds exactly one model, and the model registry is populated from the package automatically — there is no registration step.

## Choosing the Store

* **Postgres** — for relational data (profiles, references, system state). Use `NOCModel` (Django ORM).
* **MongoDB** — for document data (logs, caches, dynamic records). Use a mongoengine `Document`.

## File Name

Create `src/noc/models/<stem>.py`, where `<stem>` is the class name in lower case:

* class `MyRecord` → `myrecord.py`
* class `AS` → `asn.py` (the lower-case name is a Python keyword, so the file carries a conventional alternative name)

## Postgres Model

```python
from django.db import models

# NOC modules
from noc.core.model.base import NOCModel
from noc.core.model.mixins.model_id.base import ModelIdMixin


class MyRecord(ModelIdMixin, NOCModel):
    class Meta:
        app_label = "main"
        db_table = "myrecord"

    _model_id = "main.MyRecord"

    name = models.CharField(max_length=256, unique=True)
```

* `ModelIdMixin` is the first base class of every concrete model.
* `app_label` is a logical application name (it does not have to be a
  Django app with code); `db_table` is the Postgres table name.
* Table names are flat: the class name in lower case, without an app
  prefix. If the name is a PostgreSQL reserved word (`as`, `group`, ...),
  quote it in raw SQL queries (`connection.ops.quote_name`).

## MongoDB Model

```python
from mongoengine.document import Document
from mongoengine.fields import StringField

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin


class MyNote(ModelIdMixin, Document):
    meta = {
        "collection": "mynotes",
        "strict": False,
        "auto_create_index": False,
    }
    _model_id = "main.MyNote"

    name = StringField(unique=True)
```

Collection names are flat as well: no `noc.` prefix and no app prefix.

## Model Id

Every concrete model declares its persistent id in the `_model_id` class
attribute, placed after the `Meta` / `meta` block. The id has the form
`<app>.<Class>` and is the key for persistent artifacts: change logs,
reaction rules, dynamic profiles, stored references. It must never be
changed — if the class is renamed, the id keeps its old value.

## One Model per Module

The model loader enforces exactly one model per module: a module that
defines two or more models raises a `RuntimeError` when the model
registry is built. Keep embedded
sub-structures and non-persistent types out of the top-level module —
`partials/` and `types/` subpackages exist for that.

## Optional Feature Mixins

A model can opt into system features by adding a mixin to the base list
(after `ModelIdMixin`), all from `noc.core.model.mixins`:

* `CollectionMixin` — the model participates in collection sync.
* `FTSMixin` — the model is indexed in the full-text search.
* `LabelMixin` — the model can carry labels.
* `ResourceMixin` — the model exposes resource strings.

## Custom Models

To add a model without modifying the NOC sources, see
[Custom Models](../custom/index.md#models).

## See Also

* [Writing NOC Migrations](../writing-migration-howto/index.md) — schema changes for a new model.
* [Custom](../custom/index.md) — extending NOC from the custom directory.
