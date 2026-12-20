# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import gzip
import os
import shutil
import tarfile
import tempfile
from io import BytesIO
from pathlib import Path

# NOC modules
from noc.core.comp import smart_text
from noc.core.typing import SupportsStr
from noc.core.version import version


def safe_rewrite(
    path: str | os.PathLike[str], text: str | bytes | SupportsStr, mode: int | None = None
) -> None:
    """
    Create new file filled with "text" safely
    """
    text = smart_text(text)
    d = Path(path).parent
    if d and not d.exists():
        d.mkdir(parents=True)
    b = Path(path).name
    h, p = tempfile.mkstemp(suffix=".tmp", prefix=b, dir=d)
    f = os.fdopen(h, "w")
    f.write(text)
    f.flush()
    f.close()
    if Path(path).exists():
        Path(path).unlink()
    os.link(p, path)
    Path(p).unlink()
    if mode:
        Path(path).chmod(mode)


def write_tempfile(text: str) -> str:
    """
    Create temporary file, write content and return path
    """
    h, p = tempfile.mkstemp()
    f = os.fdopen(h, "w")
    f.write(text)
    f.close()
    return p


class temporary_file:
    """
    Temporary file context manager.
    Writes data to temporary file an returns path.
    Unlinks temporary file on exit
    USAGE:
         with temporary_file("line1\nline2") as p:
             subprocess.Popen(["wc","-l",p])
    """

    def __init__(self, text: str = "") -> None:
        self.text = text

    def __enter__(self):
        self.p = write_tempfile(self.text)
        return self.p

    def __exit__(self, type, value, tb) -> None:
        Path(self.p).unlink()


def urlopen(url, auto_deflate: bool = False):
    """
    urlopen wrapper
    """
    # Python modules
    from urllib.request import Request, urlopen

    # NOC modules
    from noc.core.http.proxy import setup_urllib_proxies

    setup_urllib_proxies()

    if url.startswith("http://") or url.startswith("https://"):
        r = Request(url, headers={"User-Agent": f"NOC/{version.version.strip()}"})
    else:
        r = url
    if auto_deflate and url.endswith(".gz"):
        u = urlopen(r)
        f = BytesIO(u.read())
        return gzip.GzipFile(fileobj=f)
    return urlopen(r)


def iter_open(path):
    """
    Generator yielding file-like objects from path
    Returns:
        Result of generator yielding file-like objects from path.
    """
    if path.endswith("tar.gz") or path.endswith("tgz"):
        tf = tarfile.open(path, "r:gz")
        for name in tf:
            f = tf.extractfile(name)
            yield f
        tf.close()
    elif path.endswith("tar.bz2") or path.endswith("tbz"):
        tf = tarfile.open(path, "r:bz")
        yield from tf
        tf.close()
    elif path.endswith(".gz"):
        f = gzip.open(path, "r")
        yield f
        f.close()
    else:
        f = Path(path).open()
        yield f
        f.close()


def make_persistent(path: str | Path, tmp_suffix: str = ".tmp") -> bool | None:
    """
    Make file persistent removing `tmp_suffix` suffix

    Args:
        path: File path
    Returns:
        True if file has been moved, false otherwise
    """
    path = str(Path(path))
    if not path.endswith(tmp_suffix):
        return False
    shutil.move(path, path[: -len(tmp_suffix)])
