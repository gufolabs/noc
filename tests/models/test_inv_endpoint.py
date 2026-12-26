# ----------------------------------------------------------------------
# Endpoint tests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.models.endpoint import Endpoint


@pytest.mark.parametrize(
    ("resource", "expected_root"),
    [
        ("a:b", "a:b"),
        ("o:1234", "o:1234"),
        ("ch:0x0023:slave", "ch:0x0023"),
        ("single", "single"),
        (None, None),
    ],
)
def test_update_root_resource(resource: str | None, expected_root: str | None) -> None:
    document = Endpoint(resource=resource)
    Endpoint._update_root_resource(None, document)
    assert document.root_resource == expected_root


def test_on_delete_without_resource() -> None:
    # Null resource must not raise in the on_delete cleanup path
    document = Endpoint(resource=None)
    document.on_delete()
