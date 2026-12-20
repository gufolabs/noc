"""
Tests of Object.get_path().
"""

# Python modules
from typing import Any, cast

# NOC modules
from noc.inv.models.object import Object, _path_cache
from noc.inv.models.objectmodel import ObjectModel
from tests.database import DatabaseInfo


def _make_object(model: ObjectModel, name: str, parent: Object | None = None) -> Object:
    o = Object(name=name, model=model, parent=parent)
    o.save()
    return o


def test_object_get_path(database: DatabaseInfo) -> None:
    m = ObjectModel(name="TestGetPath", description="")
    m.save()

    root = _make_object(m, "root")
    a = _make_object(m, "a", root)
    b = _make_object(m, "b", a)
    c = _make_object(m, "c", b)

    # Full chain from the root
    assert cast("Any", c).get_path() == [root.id, a.id, b.id, c.id]
    # Intermediate object
    assert cast("Any", b).get_path() == [root.id, a.id, b.id]
    # Root object
    assert cast("Any", root).get_path() == [root.id]
    # Levels
    assert c.level == 3
    assert b.level == 2
    assert a.level == 1
    assert root.level == 0

    # Reparenting: move c directly under the root
    c.parent = root
    c.save()
    # Invalidate the cached path
    _path_cache.pop(str(c.id), None)
    assert cast("Any", c).get_path() == [root.id, c.id]
    assert c.level == 1
