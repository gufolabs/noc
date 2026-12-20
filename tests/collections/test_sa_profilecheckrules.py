# ----------------------------------------------------------------------
# Test sa.profilecheckrules collection
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from collections import defaultdict

# Third-party modules
import pytest

# NOC modules
from noc.core.mib import mib
from noc.core.validators import is_oid
from noc.sa.models.profilecheckrule import ProfileCheckRule

from .utils import CollectionTestHelper


class PCRHelper(CollectionTestHelper):
    def __init__(self, model) -> None:
        super().__init__(model)
        self._oid_count = defaultdict(int)

    def get_object(self, path):
        obj = super().get_object(path)
        if obj.method == "snmp_v2c_get" and obj.match_method == "eq":
            self._oid_count[obj.method, mib[obj.param], obj.match_method, obj.value] += 1
        return obj

    def get_oid_count(self, param, value):
        return self._oid_count[param, value]


helper = PCRHelper(ProfileCheckRule)


def teardown_module(module=None):
    """
    Reset all helper caches when leaving module
    :return:
    """
    helper.teardown()


@pytest.fixture(scope="module", params=helper.get_fixture_params(), ids=helper.fixture_id)
def model(request: pytest.FixtureRequest) -> ProfileCheckRule:
    return helper.get_object(request.param)


rx_mib = re.compile(r"^[0-9a-z][0-9a-z\-_]::[0-9a-z][0-9a-z\-_]*(\.\d+)*$", re.IGNORECASE)


def test_oid(model: ProfileCheckRule) -> None:
    def check_oid(oid):
        if oid == "0.0":
            # For ISKRATEL VDSL-2 sysObjectID ProfileCheckRule
            return True
        if is_oid(oid):
            return True
        if "::" not in oid:
            return False
        return rx_mib.match(oid) is not None

    if model.method != "snmp_v2c_get":
        pytest.skip("Not relevant")
    assert model.param is not None, "OID rule requires param"
    assert check_oid(mib[model.param]), f"Invalid OID: '{model.param}'"
    if model.match_method != "eq":
        pytest.skip("Not relevant")
    assert check_oid(model.value)


def test_oid_unique(model: ProfileCheckRule) -> None:
    if model.method != "snmp_v2c_get" or model.match_method != "eq":
        pytest.skip("Not relevant")
    assert model.param is not None, "OID rule requires param"
    assert helper.get_oid_count(mib[model.param], model.value) == 0, (
        f"'{model.param}' == '{model.value}' is not unique"
    )
