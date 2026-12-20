# ----------------------------------------------------------------------
# noc.core.ecma48 unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.core.comp import smart_bytes
from noc.core.ecma48 import c, strip_control_sequences


def char_range(start, stop, prefix=b""):
    return b"".join(prefix + smart_bytes(chr(i)) for i in range(start, stop + 1))


@pytest.mark.parametrize(("config", "expected"), [([0, 0], 0), ([1, 11], 27), ([15, 15], 255)])
def test_c(config: list[int], expected: int) -> None:
    assert c(*config) == expected


@pytest.mark.parametrize(("config", "expected"), [(b"Lorem Ipsum", b"Lorem Ipsum")])
def test_strip_normal(config: bytes, expected: bytes) -> None:
    """Check that normal text is left untouched."""
    assert strip_control_sequences(config) == expected


@pytest.mark.parametrize(("config", "expected"), [(char_range(0, 31), b"\t\n\r")])
def test_control_survive(config, expected) -> None:
    """Check that CR, LF, and ESC survive from the C0 set."""
    assert strip_control_sequences(config) == expected


@pytest.mark.parametrize(("config", "expected"), [(char_range(64, 95, b"\x1b"), b"\x1b[")])
def test_C1_stripped(config, expected) -> None:
    """Check that the C1 set is stripped (ESC+[ survives)."""
    assert strip_control_sequences(config) == expected


@pytest.mark.parametrize(("config", "expected"), [(b"\x1b", b"\x1b")])
def test_incomplete_C1(config: bytes, expected: bytes) -> None:
    """Check that an incomplete C1 sequence is passed through."""
    assert strip_control_sequences(config) == expected


@pytest.mark.parametrize(
    ("config", "expected"),
    [
        (b"\x1b[@\x1b[a\x1b[~", b""),
        (b"\x1b[ @\x1b[/~", b""),
        (b"\x1b[0 @\x1b[0;7/~", b""),
        (b"L\x1b[@or\x1b[/~em\x1b[0 @ Ips\x1b[0;7/~um\x07", b"Lorem Ipsum"),
    ],
)
def test_CSI(config: bytes, expected: bytes) -> None:
    """
    Check that CSI sequences are stripped from the stream.

    Covers CSI sequences without P and I, with I, and with both P and I,
    as well as a fully cleaned stream.
    """
    assert strip_control_sequences(config) == expected


@pytest.mark.parametrize(("config", "expected"), [(b"\x1b[", b"\x1b[")])
def test_incomplete_CSI(config: bytes, expected: bytes) -> None:
    """Check that an incomplete CSI sequence is passed through."""
    assert strip_control_sequences(config) == expected


@pytest.mark.parametrize(
    ("config", "expected"),
    [
        (b"123\x084", b"124"),
        (b"123\x08\x08\x084", b"4"),
        (b"\x08 \x08\x08 \x08\x08 \x08\x08 test", b" test"),
    ],
)
def test_backspace(config: bytes, expected: bytes) -> None:
    """
    Check backspace handling.

    Covers a single backspace, three consecutive backspaces, and
    backspaces followed by spaces.
    """
    assert strip_control_sequences(config) == expected


@pytest.mark.parametrize(
    ("config", "expected"),
    [
        (
            (
                b"\x1b[2J\x1b[?7l\x1b[3;23r\x1b[?6l\x1b[24;27H\x1b[?25h\x1b[24;27H"
                b"\x1b[?6l\x1b[1;24r\x1b[?7l\x1b[2J\x1b[24;27H\x1b[1;24r\x1b[24;27H"
                b"\x1b[2J\x1b[?7l\x1b[1;24r\x1b[?6l\x1b[24;1H\x1b[1;24r\x1b[24;1H"
                b"\x1b[24;1H\x1b[2K\x1b[24;1H\x1b[?25h\x1b[24;1H\x1b[24;1Hswitch# "
                b"\x1b[24;1H\x1b[24;13H\x1b[24;1H\x1b[?25h\x1b[24;13H"
            ),
            b"switch# ",
        )
    ],
)
def test_ascii_mess(config: bytes, expected: bytes) -> None:
    """Check that an ASCII mess stream is cleaned correctly."""
    assert strip_control_sequences(config) == expected
