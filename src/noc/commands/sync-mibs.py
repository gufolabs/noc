# ---------------------------------------------------------------------
# Upload bundled MIBs
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import argparse
import datetime as dt
import gzip
import io
import os
import re
import time
from pathlib import Path

# Third-party modules
import orjson

# NOC modules
from noc.config import config
from noc.core.management.base import BaseCommand
from noc.core.mongo.connection import connect
from noc.core.text import ensure_search
from noc.models.mib import MIB


class Command(BaseCommand):
    help = "Upload bundled MIBs"

    def add_arguments(self, parser: argparse.ArgumentParser) -> None:
        (
            parser.add_argument(
                "-f",
                "--force",
                dest="force",
                action="store_true",
                default=False,
                help="Force reload",
            ),
        )
        parser.add_argument("args", nargs=argparse.REMAINDER, help="List of extractor names")

    rx_last_updated = re.compile(r"\"last_updated\":\s*\"([^\"]+)\"", re.MULTILINE)
    rx_version = re.compile(r"\"version\":\s*(\d+)", re.MULTILINE)
    PREFIX = config.path.collection_fm_mibs

    def handle(self, *args, **options) -> None:
        self.print("Synchronizing MIBs")
        self.sync_mibs(force=options["force"])

    def get_bundled_mibs(self):
        """
        Generator returning bundled MIBs list
        Returns:
            Yields (MIB Name, path)
        """
        for root, dirs, files in os.walk(self.PREFIX):
            for f in files:
                if not f.startswith(".") and (f.endswith(".json.gz") or f.endswith(".json")):
                    mib_name = f.split(".", 1)[0]
                    yield mib_name, str(Path(root) / f)

    def sync_mibs(self, force: bool = False) -> None:
        """
        Upload bundled MIBs
        """

        def open_mib(path: str) -> io.TextIOWrapper:
            if path.endswith(".gz"):
                return gzip.open(path, "rt", encoding="utf-8")
            return Path(path).open(encoding="utf-8")

        connect()
        for mib_name, path in self.get_bundled_mibs():
            mib = MIB.objects.filter(name=mib_name).first()
            with open_mib(path) as f:
                if mib is None:
                    self.print(f"    creating {mib_name}")
                    self.create_mib(f.read())
                    continue
                data = f.read(4096)
                match = self.rx_last_updated.search(data)
                if not match:
                    # Not in first chunk. Read rest
                    data += f.read()
                    match = ensure_search(self.rx_last_updated, data)
                last_updated = self.decode_date(match.group(1))
                if (last_updated > mib.last_updated) or force:
                    self.print(f"    updating {mib_name}")
                    self.update_mib(mib, data + f.read(), version=0)
                elif last_updated == mib.last_updated:
                    # Check internal version
                    match = self.rx_version.search(data)
                    if match:
                        version = int(match.group(1))
                    else:
                        # Read rest
                        data += f.read()
                        match = self.rx_version.search(data)
                        if match:
                            version = int(match.group(1))
                        else:
                            version = 0
                    if version > mib.version:
                        self.print(f"    updating {mib_name}")
                        self.update_mib(mib, data + f.read(), version=version)

    def decode_date(self, s):
        """
        Convert YYYY-MM-DD date to DateTime
        """
        ts = time.strptime(s, "%Y-%m-%d")
        return dt.datetime(year=ts.tm_year, month=ts.tm_mon, day=ts.tm_mday)

    def update_mib(self, mib, data, version=None) -> None:
        # Deserialize
        d = orjson.loads(data)
        # Update timestamp
        mib.last_updated = self.decode_date(d["last_updated"])
        # Update version
        if version is not None:
            mib.version = version
        mib.save()
        # Upload
        mib.clean()
        if d["data"]:
            mib.load_data(d["data"])

    def create_mib(self, data) -> None:
        # Deserialize
        d = orjson.loads(data)
        # Create MIB
        mib = MIB(
            name=d["name"],
            description=d["description"],
            last_updated=self.decode_date(d["last_updated"]),
            version=d.get("version", 0),
            depends_on=d["depends_on"],
        )
        mib.save()
        # Upload
        if d["data"]:
            mib.load_data(d["data"])
