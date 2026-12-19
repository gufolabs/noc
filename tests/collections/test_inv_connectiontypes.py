# ----------------------------------------------------------------------
# Test inv.connectiontypes collection
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.inv.models.connectiontype import ConnectionType

from .utils import CollectionTestHelper

helper = CollectionTestHelper(ConnectionType)


def teardown_module(module=None):
    """
    Reset all helper caches when leaving module
    :return:
    """
    helper.teardown()


@pytest.fixture(scope="module", params=helper.get_fixture_params(), ids=helper.fixture_id)
def model(request: pytest.FixtureRequest) -> ConnectionType:
    return helper.get_object(request.param)


def test_data_format(model: ConnectionType) -> None:
    if model.data is not None:
        assert isinstance(model.data, list), 'Connection type field "data" must have type "list"'
