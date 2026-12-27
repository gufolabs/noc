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
- `document.pyi`: `Document.clean(**kwargs)` added; the validation hook
  exists at runtime but is missing from the upstream stubs.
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
- `fields.pyi`: `LongField`, `BinaryField`, `DateField`, `FileField` and the
  GeoJSON family (`GeoJsonBaseField`, `PointField`, `LineStringField`,
  `PolygonField`, `MultiPointField`, `MultiLineStringField`,
  `MultiPolygonField`) are declared. These fields exist at runtime but are
  missing from the upstream stubs, so importing them raised
  `missing-module-member`. `LongField` mirrors `IntField`, `DateField`
  mirrors `DateTimeField`, and the GeoJSON fields type their value as a
  GeoJSON `dict[str, Any]` (mongoengine returns the normalized dict
  representation on read). `BinaryField` follows the standard
  `_ST`/`_GT` overloads with `bytes`, and `FileField` is typed `Any`
  because its value is a GridFS proxy that is not stubbed.
- `queryset/__init__.pyi`: `Q` is re-exported (imported and listed in
  `__all__`) so that `from mongoengine.queryset import Q` resolves; the
  upstream `__all__` only lists `QuerySet`.
- `fields.pyi`: `BaseField` is intentionally not re-exported. Making
  `from mongoengine.fields import BaseField` resolvable re-validates all
  NOC custom fields that subclass `BaseField` and declare only `__init__`
  (e.g. `PlainReferenceField`), which currently adds hundreds of
  `invalid-argument-type` diagnostics. Re-apply once those fields declare
  their constructor via `__new__`.

When upgrading `mongo-types`, re-copy the stubs and re-apply the patches.
