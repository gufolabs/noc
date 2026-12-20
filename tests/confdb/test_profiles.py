# ----------------------------------------------------------------------
# Run tests over tests/confdb/profiles
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
import yaml
from pathlib import Path
from typing import cast

# Third-party modules
import pytest

# NOC modules
from noc.core.confdb.tokenizer.base import tokenizer_loader
from noc.core.handler import get_handler
from noc.core.ip import IP
from noc.core.profile.loader import loader as profile_loader
from noc.core.profile.names import mangle_profile_name

PREFIX = ("tests", "confdb", "profiles")

rx_ipv4_class = re.compile(r"IPv4\(\d+\.\d+\.\d+\.\d+\)")


def iter_test_paths():
    base = Path(*PREFIX)
    for root, dirs, files in base.walk():
        for f in files:
            if f.startswith(".") or not f.endswith(".yml"):
                continue
            yield (root / f).relative_to(base)


class MockProfile:
    def __init__(self, profile_cls) -> None:
        self.profile = profile_cls()

    def get_profile(self):
        return self.profile


class MockManagedObject:
    def __init__(self, profile) -> None:
        self.profile = MockProfile(profile)


def create_ip(loader, node):
    value = loader.construct_scalar(node)
    return IP.prefix(value)


class Loader(yaml.SafeLoader):
    pass


yaml.add_constructor("!IP", create_ip, Loader)


@pytest.mark.parametrize("path", list(iter_test_paths()))
def test_profile(path) -> None:
    # Open YAML
    full_path = Path(*PREFIX) / path
    with full_path.open() as f:
        test = yaml.load(f.read(), Loader)
    # Check test format
    assert "config" in test, "Test must have 'config' section"
    assert test["config"], "Config section must be non-empty"
    assert "result" in test, "Test must have 'result' section"
    assert test["result"], "Result section must be non-empty"
    assert isinstance(test["result"], list), "Result section must be list"
    # Load profile
    profile_name = ".".join(path.parts[:2])
    profile = profile_loader.get_profile(profile_name)
    assert profile, f"Invalid profile '{profile_name}'"
    # Create mock object
    mo = MockManagedObject(profile=profile)
    # Setup tokenizer
    tokenizer_name, tokenizer_conf = profile.get_config_tokenizer(mo)
    tokenizer_cls = tokenizer_loader.get(tokenizer_name)
    assert tokenizer_cls, "Tokenizer not found"
    tokenizer = tokenizer_cls(test["config"], **tokenizer_conf)
    # Setup normalizer
    normalizer_name, normalizer_conf = profile.get_config_normalizer(mo)
    if not normalizer_name.startswith("noc."):
        normalizer_name = f"noc.adapters.{mangle_profile_name(cast('str', profile.name))}.confdb.normalizer.{normalizer_name}"
    normalizer_cls = get_handler(normalizer_name)
    assert normalizer_cls, "Normalizer not found"
    normalizer = normalizer_cls(mo, tokenizer, **normalizer_conf)
    # Check result
    result = list(normalizer)
    expected = [tuple(x) for x in test["result"]]
    assert result == expected
