# Vendored type stubs

Vendored PEP 561 stubs, referenced by `[tool.ty.environment] extra-paths` in
`pyproject.toml`.

## mongoengine-stubs

Copy of `mongoengine-stubs` from `mongo-types` (0.15.1) with local patches:

- `document.pyi`: `Document.id` (`ObjectId | None`), `Document.pk` (`object`)
  and `Document.objects` (`QuerySet[Self]`) added. These members are created
  by `TopLevelDocumentMetaclass` at runtime and are missing from the upstream
  stubs.

When upgrading `mongo-types`, re-copy the stubs and re-apply the patches.
