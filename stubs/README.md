# Vendored type stubs

Vendored PEP 561 stubs, referenced by `[tool.ty.environment] extra-paths` in
`pyproject.toml`.

## mongoengine-stubs

Copy of `mongoengine-stubs` from `mongo-types` (0.15.1) with local patches:

- `document.pyi`: `Document.id` (`ObjectId | None`), `Document.pk` (`object`)
  and `Document.objects` (`QuerySet[Self]`) added. These members are created
  by `TopLevelDocumentMetaclass` at runtime and are missing from the upstream
  stubs.
- `document.pyi`: nested `Document.MultipleObjectsReturned` added, mirroring
  the per-model exception classes created by `TopLevelDocumentMetaclass`
  for every concrete document.
- `document.pyi`: `Document._meta` and `EmbeddedDocument._meta` typed as
  `Any` instead of the upstream `_UnderMetaDict` TypedDict. At runtime
  `_meta` is a `MetaDict` (a `dict` subclass with dynamic attributes),
  and NOC code accesses Django-style keys such as `db_table` on model
  unions that may also hold documents; the TypedDict made those unions
  unresolvable.
- `fields.pyi`: `ListField.__new__` overloads accept the `unique` keyword
  argument. Without it, `ListField(StringField(), unique=True)` falls back
  to the unparameterized `ListField[_T]`, and the `__get__` overloads stop
  matching on model classes that declare unique list fields.
- `fields.pyi`: `ReferenceField` and `LazyReferenceField` declare their
  constructor signature via `__new__` instead of the upstream `__init__`.
  Without this, `ty` validates the call against the inherited
  `BaseField.__new__`, whose first positional parameter is `db_field: str`,
  so `ReferenceField(SomeModel)` is rejected even though the runtime
  accepts a document class as well as a string.

When upgrading `mongo-types`, re-copy the stubs and re-apply the patches.
