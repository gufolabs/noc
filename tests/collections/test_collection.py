# ----------------------------------------------------------------------
# Test collections
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import io
from collections.abc import Iterable
from pathlib import Path
from typing import Any, cast

# Third-party modules
import orjson
import pytest
from mongoengine.document import Document

# NOC modules
from noc.core.collection.config import get_collection_config, has_collection_config
from noc.core.model.mixins.collection import CollectionMixin
from noc.models import COLLECTIONS, DB_MODEL_TYPE, get_model, is_document, iter_model_id
from tests.database import DatabaseInfo

ROOT = Path("collections")


def iter_path() -> Iterable[Path]:
    exclude = {ROOT / "package.json"}
    for fn in ROOT.rglob("*.json"):
        if fn not in exclude:
            yield fn


def iter_collections() -> Iterable[str]:
    """Return collection names as directories in collections/."""
    for d in sorted(ROOT.iterdir()):
        if d.is_dir():
            yield d.name


def iter_items(path: Path) -> Iterable[dict[str, Any]]:
    """
    Iterate all items of a collection JSON file.

    The file may contain a single record (dict), a plain list of
    records, or a bundle (dict with $type == "bundle" and "items").

    Args:
        path: Path to the JSON file.

    Yields:
        Item dicts.
    """
    with path.open() as fp:
        data = orjson.loads(fp.read())
    if isinstance(data, list):
        yield from data
    elif isinstance(data, dict) and data.get("$type") == "bundle":
        yield from data.get("items", [])
    else:
        yield data


@pytest.mark.parametrize("path", list(iter_path()), ids=str)
def test_json(path: Path) -> None:
    with path.open() as fp:
        data = orjson.loads(fp.read())
    # @todo: Replace with assert
    if "$collection" not in data:
        # pytest.xfail("$collection is missed")
        return
    assert path.parts[1] == data["$collection"]
    for item in iter_items(path):
        assert "uuid" in item, f"No uuid in item: {path}"


@pytest.mark.parametrize("name", list(iter_collections()), ids=str)
def test_uuid_unique(name: str) -> None:
    seen: dict[str, Path] = {}
    for path in sorted((ROOT / name).rglob("*.json")):
        for item in iter_items(path):
            uuid = item.get("uuid")
            assert uuid, f"No uuid in item: {path}"
            prev = seen.get(uuid)
            assert prev is None, f"UUID {uuid} collision: {prev} and {path}"
            seen[uuid] = path


def _collection_name(model: DB_MODEL_TYPE) -> str:
    """Return json collection name for the model class."""
    return get_collection_config(model).name


MODELS_BY_COLLECTION: dict[str, DB_MODEL_TYPE] = {
    _collection_name(m): m for c in COLLECTIONS if (m := get_model(c))
}

# Collection name -> its position in the COLLECTIONS list
COLLECTION_POSITION: dict[str, int] = {
    name: i for i, c in enumerate(COLLECTIONS) if (name := _collection_name(get_model(c)))
}


def _depends_on(model: DB_MODEL_TYPE) -> list[str]:
    """Return depends_on collection names for the model class."""
    cfg = get_collection_config(model)
    return cfg.depends_on or []


@pytest.mark.parametrize("name", list(MODELS_BY_COLLECTION), ids=str)
def test_collection_order(name: str) -> None:
    """
    COLLECTIONS must be a valid topological order.

    Each depends_on entry of a collection must reference a known
    collection positioned earlier in COLLECTIONS, so that referenced
    records are synchronized first.
    """
    model = MODELS_BY_COLLECTION[name]
    for dep in _depends_on(model):
        assert dep in COLLECTION_POSITION, f"{name}: unknown dependency: {dep}"
        assert COLLECTION_POSITION[dep] < COLLECTION_POSITION[name], (
            f"{name} depends on {dep}, but {dep} is positioned later in COLLECTIONS"
        )


@pytest.mark.parametrize("model_path", COLLECTIONS, ids=str)
def test_collection_config_declared(model_path: str) -> None:
    """
    Every model in COLLECTIONS must declare _json_collection.

    Missing configuration breaks collection synchronization
    (BaseCollection fail-fast), so catch it here per model.
    """
    cfg = get_collection_config(get_model(model_path))
    assert cfg.name


@pytest.mark.parametrize("model_id", list(iter_model_id()), ids=str)
def test_collection_mixin_membership(model_id: str) -> None:
    """
    CollectionMixin members must declare the _json_collection
    configuration, and the COLLECTIONS sync list must only contain
    mixin members.

    The reverse direction (configuration implies mixin) is not
    enforced: a model may declare the configuration without
    implementing the full contract (see sa.ReactionRule).
    """
    model = get_model(model_id)
    has_mixin = issubclass(model, CollectionMixin)
    assert not has_mixin or has_collection_config(model), (
        f"{model_id}: CollectionMixin member without _json_collection"
    )
    assert model_id not in COLLECTIONS or has_mixin, (
        f"{model_id}: COLLECTIONS lists a model without CollectionMixin"
    )


def test_collection_to_json_contract() -> None:
    """
    Every CollectionMixin member must override the to_json() contract
    method; the mixin stub raises NotImplementedError and would break
    the web JSON endpoints (ExtDocApplication registers them based on
    the to_json attribute).
    """
    for model_id in iter_model_id():
        model = get_model(model_id)
        if not issubclass(model, CollectionMixin):
            continue
        assert getattr(model, "to_json", CollectionMixin.to_json) is not CollectionMixin.to_json, (
            f"{model_id}: to_json is not overridden"
        )


def test_collection_default_json_path() -> None:
    """
    Models without their own get_json_path must inherit the mixin
    default (the name-based JSON file path).
    """
    for model_path in ("main.ModelTemplate", "sa.ObjectDiscoveryRule"):
        model = get_model(model_path)
        assert getattr(model, "get_json_path", None) is CollectionMixin.get_json_path, model_path


def _unique_constraints(model: DB_MODEL_TYPE) -> list[tuple[str, ...]]:
    """
    Return unique constraints of the model as field name tuples.

    Includes unique_fields of the collection configuration and
    individually unique fields.
    """
    cfg = get_collection_config(model)
    if is_document(model):
        fields: Any = cast("type[Document]", model)._fields
        keys: list[str | tuple[str, ...]] = list(cfg.unique_fields or [])
        keys.extend(n for n, f in fields.items() if getattr(f, "unique", False))
    else:
        keys = list(cfg.unique_fields or [])
        keys.extend(f.name for f in model._meta.local_fields if f.unique)
    # Deduplicate (unique_fields and unique=True may overlap)
    return list(dict.fromkeys(k if isinstance(k, tuple) else (k,) for k in keys))


def _item_value(item: dict[str, Any], field: str) -> Any:
    """Return model field value from a JSON item, including ref__lookup forms."""
    if field in item:
        return item[field]
    for k, v in item.items():
        if k.startswith(field + "__"):
            return v
    return None


def _norm(v: Any) -> Any:
    """Make a value hashable for collision detection."""
    match v:
        case list():
            return tuple(sorted(str(x) for x in v))
        case dict():
            return repr(v)
        case _:
            return v


@pytest.mark.parametrize("name", list(iter_collections()), ids=str)
def test_unique_fields(name: str) -> None:
    model = MODELS_BY_COLLECTION.get(name)
    if model is None:
        pytest.skip(f"No model for collection {name}")
    constraints = _unique_constraints(model)
    if not constraints:
        pytest.skip("No unique constraints")
    seen: dict[tuple[Any, ...], tuple[str, Path]] = {}
    for path in sorted((ROOT / name).rglob("*.json")):
        for item in iter_items(path):
            for fields in constraints:
                value = tuple(_norm(_item_value(item, f)) for f in fields)
                if any(v is None for v in value):
                    continue
                label = " ".join(f"{f}={v!r}" for f, v in zip(fields, value))
                prev = seen.get((fields, value))
                assert prev is None, f"Duplicate unique {label}: {prev[0]} and {path}"
                seen[(fields, value)] = (label, path)


def test_bulk_insert_clean(database: DatabaseInfo) -> None:
    """
    A clean (empty) database collection must be populated by a single
    bulk insert on sync, with references resolved and state saved.
    """
    # NOC modules
    from noc.core.collection.base import Collection

    model = get_model("sa.ActionCommands")
    assert is_document(model)
    # .objects manager is added dynamically by metaclasses, not visible in stubs
    doc_model = cast("type[Document]", model)
    c: Collection = Collection.create(model)
    items = c.get_items()
    assert items
    # Wipe the database collection and the sync state to emulate a clean install
    doc_model._get_collection().drop()
    c.get_state_collection().delete_one({"_id": c.name})
    c = Collection.create(model)
    c.stdout = io.StringIO()
    assert c.is_clean()
    c.sync()
    assert not c.partial_errors
    assert cast("Any", doc_model).objects.count() == len(items)
    assert set(c.get_state()) == set(items)
    assert f"[{c.name}] Creating {len(items)} objects" in c.stdout.getvalue()
