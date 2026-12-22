# NOC Models — Agent Guidelines

## Package Layout

The model package is **flat**: `src/noc/models/<model>.py`. Django apps are no longer model containers — an app is a plain Django app without a `models/` directory.

Three tiers:

- **Top-level modules** — one module per DB model (`NOCModel` / mongoengine `Document`). These are the only modules that belong to the model registry.
- **`partials/`** — embedded partials: `EmbeddedDocument` classes and the modules fully absorbed into them.
- **`types/`** — non-persistent type classes: Pydantic models, dataclasses, enums, and value objects extracted from model modules.

`partials/` and `types/` are **leaves**: they must not import top-level model modules (that would create import cycles). They may import `core/` modules, each other, and each other's submodules.

## Naming Policy

- Model module stem is the class name lowercased. The single exception: `peer.AS` → `asn.py` (Python keyword).
- Extracted partial/type classes use the class name lowercased. On a stem collision (with another extracted class or with an existing module) the parent module is prefixed: `<parent>_<class>`, e.g. `partials/alarmrule_match.py`, `partials/thresholdprofile_thresholdconfig.py`.
- A type-only module is **absorbed** (deleted, its classes moved) only if every top-level definition in it is an extracted class. Modules that also contain functions or constants are not absorbed — they move to `types/` whole (e.g. `afi.py`, `utils.py`).

## Re-exports

A model module re-exports every class extracted out of it so existing `from noc.models.<module> import <Class>` call sites keep working:

```python
from noc.models.partials.alarmrule_match import Match  # noqa: F401
```

Rules:

- Re-export lines live in the **leading top-level import block** (column 0, before any `class`/`def` statement). Placing them after class bodies causes `NameError`.
- Every re-export carries `# noqa: F401` (NOC marks F401 as `unfixable` in `pyproject.toml`).
- The re-export target is the file whose **class body** matches the original class. Several partials/types files may define classes with the same name (`CapsItem`, `ParamItem`, `Match`, `PoolItem`, ...); resolve the destination by comparing class bodies against the pre-extraction source, never by name alone.

## Import Rules

- Imports are **absolute** (`from noc.models.<module> import X`) everywhere, including inside the package.
- Runtime imports of classes used at runtime (e.g. `EmbeddedDocumentListField(CapsItem)`, `Protocol.get_by_code()`) must be real imports, not `TYPE_CHECKING`-only ones.
- `partials/` and `types/` files that use `TYPE_CHECKING` together with dataclass annotations need `from __future__ import annotations` (PEP 649 makes annotations lazy on Python 3.14, but the annotation must still evaluate correctly at class creation for dataclasses).

## Model Identity

- Every concrete model class declares an explicit persistent id: `_model_id: ClassVar[str]`, placed **after** the class `Meta` / `meta` block (NOC convention: `Meta` immediately after the docstring).
- `get_model_id()` is a `@classmethod` provided by `ModelIdMixin` (`noc.core.model.mixins.model_id.base`), which is the first base of every concrete model class.
- `_model_id` values are **persistent identifiers** (referenced by migrations, stored data, and other systems) and must never change.
- Runtime model detection must use `issubclass(cls, Model) or issubclass(cls, Document)` (Django `Model` / mongoengine `Document`). Never `issubclass(cls, NOCModel)`: `NOCModelBase.__new__` swaps `NOCModel` out of the MRO for `django.db.models.Model` at class-creation time.

## Out of Scope

- **Framework dataclass definitions live in `noc/core/models/`** (`cfgmetrics`, `cfgactions`, `cfgactioncommands`, `cfginteractions`, `escalationpolicy`, `inputsources`, `problem`, `sensorprotos`, `serviceinstanceconfig`, `servicestatus`, `valuetype`). They are configuration/data types, not models: do not move them into this package or its subpackages.
- **ClickHouse models stay in `noc/bi/models/`.** `noc.core.clickhouse.loader.ModelLoader` hardcodes `base_path = ("bi", "models")`; moving CH models here breaks `migrate-ch` until the loader is re-pointed.
- `models/__init__.py` carries the `# TESTS: ALLOW_NON_EMPTY_INIT` marker (lazy loading and utilities). `partials/__init__.py` and `types/__init__.py` must remain empty.

## Validation

- `./scripts/run-dev ruff check` and `./scripts/run-dev ruff format` must pass; intentional re-exports are exempt via `# noqa: F401`.
- `./scripts/run-dev ty check` is compared against the local baseline (`.ty/baseline.json`, gitignored). Relocating a class can surface latent type diagnostics that are identical to the pre-move code; triage them and, if pre-existing, absorb them via `ty check --update-baseline`.
- The full pytest suite requires the complete test infrastructure (PostgreSQL, MongoDB, ClickHouse, Kafka — see [tests/AGENTS.md](../../../tests/AGENTS.md)) and runs in CI; do not expect it to pass in a bare environment.
