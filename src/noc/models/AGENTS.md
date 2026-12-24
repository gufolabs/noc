# NOC Models — Agent Guidelines

## Package Layout

The model package is **flat**: `src/noc/models/<model>.py`. Django apps are no longer model containers — an app is a plain Django app without a `models/` directory.

Three tiers:

- **Top-level modules** — one module per DB model (`NOCModel` / mongoengine `Document`).
- **`partials/`** — embedded partials: `EmbeddedDocument` classes, modules fully absorbed into them, and **auxiliary concrete models** — DB models attached to a main model (e.g. `partials/prefixtableprefix.py` next to `prefixtable.py`).
- **`types/`** — non-persistent type classes: Pydantic models, dataclasses, enums, and value objects extracted from model modules.
- **`ch/`** — ClickHouse model modules (`noc.core.clickhouse.model.Model`), discovered by `noc.core.clickhouse.loader.ModelLoader` (`base_path = ("models", "ch")`). A separate ORM world (CH tables, not DB records): these modules are **not** indexed by the flat model registry. In-package imports to top-level models are relative (`from ..useraccess import UserAccess`), same convention as `partials/`/`types/`.

`partials/` and `types/` are **leaves**: they must not import top-level model modules (that would create import cycles). They may import `core/` modules, each other, and each other's submodules.

**Exception — auxiliary concrete models.** A concrete model in `partials/` that is attached to a main model may import that parent module at the top level: its fields (`ForeignKey(Parent)`, ...) need the parent class at class-creation time. The direction is strictly child → parent; the parent module must never import the child at the top level. External visibility is provided by a PEP 562 `__getattr__` proxy at the end of the parent module, so `from noc.models.<parent> import <Child>` keeps working without any import-time cycle (see “Proxy re-exports” below).

## Naming Policy

- Model module stem is the class name lowercased. The single exception: `peer.AS` → `asn.py` (Python keyword).
- Extracted partial/type classes use the class name lowercased. On a stem collision (with another extracted class or with an existing module) the parent module is prefixed: `<parent>_<class>`, e.g. `partials/alarmrule_match.py`, `partials/thresholdprofile_thresholdconfig.py`.
- A type-only module is **absorbed** (deleted, its classes moved) only if every top-level definition in it is an extracted class. Modules that also contain functions or constants are not absorbed — they move to `types/` whole (e.g. `afi.py`, `utils.py`).

## Re-exports

A model module re-exports every class extracted out of it so existing `from noc.models.<module> import <Class>` call sites keep working:

```python
from .partials.alarmrule_match import Match  # noqa: F401
```

Rules:

- Re-export lines live in the **leading top-level import block** (column 0, before any `class`/`def` statement). Placing them after class bodies causes `NameError`.
- Every re-export carries `# noqa: F401` (NOC marks F401 as `unfixable` in `pyproject.toml`).
- The re-export target is the file whose **class body** matches the original class. Several partials/types files may define classes with the same name (`CapsItem`, `ParamItem`, `Match`, `PoolItem`, ...); resolve the destination by comparing class bodies against the pre-extraction source, never by name alone.

## Proxy re-exports (PEP 562)

A top-level re-export is impossible when the extracted class references the parent model at class-creation time (fields): the parent re-export plus the child's parent import would be an import cycle in either import order. In that case the parent module ends with a lazy `__getattr__` proxy:

```python
def __getattr__(name: str) -> type:
    """Proxy auxiliary models that live in the partials subpackage."""
    if name == "PrefixTablePrefix":
        from .partials.prefixtableprefix import PrefixTablePrefix

        return PrefixTablePrefix
    msg = f"module {__name__!r} has no attribute {name!r}"
    raise AttributeError(msg)
```

Rules:

- One proxy per parent module, covering every auxiliary model moved out of it; in-package consumers use the relative partials path (see “Import Rules”), everything outside the package goes through the parent module.
- The parent's own method bodies that use the auxiliary model keep an explicit lazy import inside the method (the proxy is for external consumers, not for in-module references).
- Annotation-only references in the parent use an `if TYPE_CHECKING:` import; the module needs `from __future__ import annotations` if it has no other way to defer them.

## Import Rules

- **Inside the package** all cross-references are **relative** to the importing file, including between top-level model modules (`from .label import Label`): `.partials.<stem>` / `.types.<stem>` / `.<sibling>` from a top-level model module, `.<sibling>` / `..types.<stem>` / `..<parent>` from a `partials/` file, `.<sibling>` / `..partials.<stem>` / `..<parent>` from a `types/` file; package-root utilities (`get_model`, ...) — `from . import` / `from .. import` by depth.
- **Outside the package** only absolute paths are used: `noc.models.<module>` for top-level models, the parent module (via its `__getattr__` proxy) for auxiliary concrete models. Shared substructure names — embedded documents, enums, dataclasses, value objects and utility functions that have no single owning model module (e.g. `noc.models.partials.capsitem.CapsItem`, `noc.models.types.alarmwatch.Effect`, `noc.models.types.utils.get_alarm`) — keep their `noc.models.partials.<stem>` / `noc.models.types.<stem>` paths: they are the canonical public API for these names, and out-of-package code may import them directly. A class is re-exported by a top-level module only when it was extracted from that one module; names imported by several model modules (shared fields) are never re-exported.
- Runtime imports of classes used at runtime (e.g. `EmbeddedDocumentListField(CapsItem)`, `Protocol.get_by_code()`) must be real imports, not `TYPE_CHECKING`-only ones.
- `partials/` and `types/` files that use `TYPE_CHECKING` together with dataclass annotations need `from __future__ import annotations` (PEP 649 makes annotations lazy on Python 3.14, but the annotation must still evaluate correctly at class creation for dataclasses).

## Model Registry

The model registry is **self-populating** (no hand-maintained `_MODELS` dict):

- `ModelLoader` (Gufo `Loader`, `noc.core.model.loaders.base`) scans the top-level modules plus `partials/` (auxiliary concrete models) and enforces **exactly one registered model per module** at scan time (`iter_members` guard; multiple classes raise `RuntimeError` with the stem in the message). `types/` is never scanned.
- Custom model shadows (`noc.custom.models.*`) are picked up via `iter_customized_bases` (same convention as migrations): a `custom` stem overrides the core one, a stem with no core module is an addition.
- The id → class map is built **lazily** on the first `models_by_id()` / `get_model()` / `iter_model_id()` call (`import noc.models` does no scanning). `load_models()` is a forced warm-up.
- ClickHouse models are **out of scope** for the loader (BI deferral): they join the registry through the static `_EXTRA_MODELS` entries in `models/__init__.py`.
- Derived feature registries: `FTS_MODELS` and `RESOURCE_MODELS` are computed during the one-time registry build (mixin membership in the same scan pass) and exposed lazily (PEP 562 `__getattr__`); consumers using `from noc.models import FTS_MODELS` / `RESOURCE_MODELS` are unchanged.
- `LABEL_MODELS` and `COLLECTIONS` stay **literals**: LABEL_MODELS additionally covers `fm.ActiveAlarm`, which supports labels without `LabelMixin` (pre-existing semantics), COLLECTIONS preserves the topological `depends_on` order. The registry guard is `tests/models/test_0010_label_mixin.py::test_label_models_registry`.
- `_STEM_EXCEPTIONS` maps a model id to a non-lowercased stem and is the single source of truth for the stem-naming contract test (step 3.3).
- New model modules need **no registry edits**: the id comes from `_model_id`, the stem from the class name. Golden registry tests (`tests/models/test_0012_registry.py`) pin the legacy id floor.

## Model Identity

- Every concrete model class declares an explicit persistent id: `_model_id: ClassVar[str]`, placed **after** the class `Meta` / `meta` block (NOC convention: `Meta` immediately after the docstring).
- `get_model_id()` is a `@classmethod` provided by `ModelIdMixin` (`noc.core.model.mixins.model_id.base`), which is the first base of every concrete model class.
- `_model_id` values are **persistent identifiers** (referenced by migrations, stored data, and other systems) and must never change.
- Runtime model detection must use `issubclass(cls, Model) or issubclass(cls, Document)` (Django `Model` / mongoengine `Document`). Never `issubclass(cls, NOCModel)`: `NOCModelBase.__new__` swaps `NOCModel` out of the MRO for `django.db.models.Model` at class-creation time.

## Out of Scope

- **Framework dataclass definitions live in `noc/core/models/`** (`cfgmetrics`, `cfgactions`, `cfgactioncommands`, `cfginteractions`, `escalationpolicy`, `inputsources`, `problem`, `sensorprotos`, `serviceinstanceconfig`, `servicestatus`, `valuetype`). They are configuration/data types, not models: do not move them into this package or its subpackages.
- **ClickHouse models live in the `ch/` subpackage** of this package (see above). Their `NestedModel` sub-structures stay in the CH module file (a CH nested field shape, not a registry model). Custom CH model overrides go to `custom/models/ch/<stem>.py`.
- `models/__init__.py` carries the `# TESTS: ALLOW_NON_EMPTY_INIT` marker (lazy loading and utilities). `partials/__init__.py` and `types/__init__.py` must remain empty.

## Validation

- `./scripts/run-dev ruff check` and `./scripts/run-dev ruff format` must pass; intentional re-exports are exempt via `# noqa: F401`.
- `./scripts/run-dev ty check` is compared against the local baseline (`.ty/baseline.json`, gitignored). Relocating a class can surface latent type diagnostics that are identical to the pre-move code; triage them and, if pre-existing, absorb them via `ty check --update-baseline`.
- The full pytest suite requires the complete test infrastructure (PostgreSQL, MongoDB, ClickHouse, Kafka — see [tests/AGENTS.md](../../../tests/AGENTS.md)) and runs in CI; do not expect it to pass in a bare environment.
