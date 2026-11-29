# ----------------------------------------------------------------------
# ./noc crashinfo
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import argparse
import datetime as dt
import operator
import re
import stat
from pathlib import Path

# Third-party modules
import orjson

# NOC modules
from noc.config import config
from noc.core.comp import smart_text
from noc.core.management.base import BaseCommand


class Command(BaseCommand):
    PREFIX = config.path.cp_new

    rx_xtype = re.compile(r"^<(?:type|class) '(?P<xtype>[^']+)'>\s+")

    def add_arguments(self, parser: argparse.ArgumentParser) -> None:
        subparsers = parser.add_subparsers(dest="cmd", required=True)
        # list command
        subparsers.add_parser("list")
        # view command
        view_parser = subparsers.add_parser("view")
        view_parser.add_argument("view_uuids", nargs=argparse.REMAINDER, help="Crashinfo UUIDs")
        # clear command
        clear_parser = subparsers.add_parser("clear")
        clear_parser.add_argument("clear_uuids", nargs=argparse.REMAINDER, help="Crashinfo UUIDs")

    def handle(self, cmd, *args, **options):
        return getattr(self, f"handle_{cmd}")(*args, **options)

    def handle_list(self):
        # Get last update timestamp
        if Path(".git/index").exists():
            uts = Path(".git/index").stat()[stat.ST_MTIME]
        else:
            uts = 0
        # Build list
        fl = []
        p = Path(self.PREFIX)
        if p.exists():
            for path in p.iterdir():
                if not path.name.endswith(".json"):
                    continue
                ts = path.stat().st_mtime
                t = dt.datetime.fromtimestamp(ts)
                with path.open() as f:
                    data = orjson.loads(f.read())
                service = data["process"]
                if service.startswith("services/") and service.endswith("/service.py"):
                    service = service[9:-11]
                elif service.startswith("commands/"):
                    service = f"noc {service[9:-3]}"
                x = "Unknown exception"
                for xline in data["traceback"].splitlines()[:7]:
                    sl = str(xline)
                    if sl.startswith("EXCEPTION: "):
                        x = sl[11:]
                        break
                x = self.rx_xtype.sub(lambda match: f"{match.group('xtype')}: ", x)
                x = smart_text(x)[:100].encode("utf-8")
                fl.append(
                    {
                        "uuid": path.name[:-5],
                        "time": t,
                        "status": "*" if uts and ts > uts else " ",
                        "service": service,
                        "exception": x.decode(),
                    }
                )
        fs = "%s %36s  %19s  %-29s %-s\n"
        self.stdout.write(fs % ("N", "UUID", "Time", "Service", "Exception"))
        for line in sorted(fl, key=operator.itemgetter("time"), reverse=True):
            self.stdout.write(
                fs
                % (
                    line["status"],
                    line["uuid"],
                    line["time"].isoformat(),
                    line["service"],
                    line["exception"],
                )
            )

    def handle_view(self, view_uuids, *args, **options):
        for u in view_uuids:
            path = Path(self.PREFIX) / f"{u}.json"
            if not path.exists():
                self.stderr.write(f"Crashinfo not found: {u}\n")
                path = Path(u)
                if not path.exists():
                    continue
            with path.open() as f:
                data = orjson.loads(f.read())
            self.stdout.write(data["traceback"])
            self.stdout.write("\n\n")

    def handle_clear(self, clear_uuids, *args, **options):
        if not clear_uuids:
            self.stdout.write(
                "Use './noc crashninfo clear all' for clear all crashinfo or"
                " './noc crashinfo clear UUID1 UUID2 ...'\n"
            )
        if clear_uuids and clear_uuids[0] == "all":
            clear_uuids = [
                p.name[:-5] for p in Path(self.PREFIX).iterdir() if p.name.endswith(".json")
            ]
        for u in clear_uuids:
            path = Path(self.PREFIX) / f"{u}.json"
            if not path.exists():
                self.stderr.write(f"Crashinfo not found: {u}\n")
            else:
                self.stdout.write(f"Removing {u}\n")
                path.unlink()
