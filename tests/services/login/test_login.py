# ----------------------------------------------------------------------
# Test login service
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import datetime as dt

# Third-party modules
import pytest

# NOC modules
from noc.services.login.auth import get_exp_from_jwt, get_jwt_token, get_user_from_cert_subject
from noc.services.login.service import parse_revoked_expired


@pytest.mark.parametrize(
    ("subj", "expected"),
    [
        ("myuser", "myuser"),
        ("CN=admin,O=Gufo Labs,L=Milano,ST=MI,C=IT", "admin"),
        ("CN=admin", "admin"),
        ("emailAddress=admin@example.com,CN=admin,O=Gufo Labs,L=Milano,ST=MI,C=IT", "admin"),
    ],
)
def test_user_from_cert_subject(subj: str, expected: str) -> None:
    user = get_user_from_cert_subject(subj)
    assert user == expected


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        # Legacy naive format (UTC by construction)
        ("2026-12-26T10:00:00", dt.datetime(2026, 12, 26, 10, 0, 0, tzinfo=dt.UTC)),
        # UTC-offset format
        ("2026-12-26T10:00:00+00:00", dt.datetime(2026, 12, 26, 10, 0, 0, tzinfo=dt.UTC)),
    ],
)
def test_parse_revoked_expired(raw: str, expected: dt.datetime) -> None:
    assert parse_revoked_expired(raw) == expected


def test_parse_revoked_expired_round_trip() -> None:
    original = dt.datetime.fromtimestamp(1798000000, dt.UTC)
    parsed = parse_revoked_expired(original.isoformat())
    assert parsed == original
    assert parsed.tzinfo is not None


def test_jwt_exp_round_trip() -> None:
    token = get_jwt_token("testuser", expire=60)
    exp = get_exp_from_jwt(token)
    now_ts = dt.datetime.now(dt.UTC).timestamp()
    assert abs(exp - now_ts - 60) < 5
