# ---------------------------------------------------------------------
# Import data from CSV
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import argparse
import sys
from pathlib import Path

# Third-party modules
from django.apps import apps

# NOC modules
from noc.core.csvutils import IR_FAIL, IR_SKIP, IR_UPDATE, csv_import
from noc.core.debug import error_report
from noc.core.management.base import BaseCommand, CommandError
from noc.core.mongo.connection import connect
from noc.models import load_models
from noc.sa.models.managedobject import ManagedObject  # noqa: F401


class Command(BaseCommand):
    help = "Import data from csv file"

    def add_arguments(self, parser: argparse.ArgumentParser) -> None:
        (parser.add_argument("-r", "--resolve", dest="resolve", action="store", default="fail"),)
        (parser.add_argument("-d", "--delimiter", dest="delimiter", action="store", default=","),)
        parser.add_argument("args", nargs=argparse.REMAINDER, help="List of extractor names")

    def _usage(self) -> None:
        self.print("Usage:")
        self.print(
            f"{sys.argv[0]} csv-import [--resolve=action] [--delimiter=<char>] <model> <file1> .. <fileN>"
        )
        self.print("<action> is one of:")
        self.print("        fail - fail when record is already exists")
        self.print("        skip - skip duplicated records")
        self.print("        update - update duplicated records")
        self.print("<model> is one of:")
        load_models()
        for m in apps.get_models():
            t = m._meta.db_table
            app, model = t.split("_", 1)
            self.print(f"{app}.{model}")
        sys.exit(1)

    def handle(self, *args, **options) -> None:
        connect()
        try:
            self._handle(*args, **options)
        except CommandError as why:
            raise CommandError(why) from why
        except SystemExit:
            pass
        except Exception:
            error_report()

    def _handle(self, *args, **options):
        if len(args) < 1:
            self._usage()
        r = args[0].split(".")
        if len(r) != 2:
            self._usage()
        app, model = r
        load_models()
        m = apps.get_model(app, model)
        if not m:
            return self._usage()
        try:
            resolve = {"fail": IR_FAIL, "skip": IR_SKIP, "update": IR_UPDATE}[options["resolve"]]
        except KeyError as e:
            msg = f"Invalid resolve option: {options['resolve']}"
            raise CommandError(msg) from e
        # Begin import
        for f in args[1:]:
            self.print(f"Importing {f}")
            with Path(f).open() as f:
                count, error = csv_import(m, f, resolution=resolve, delimiter=options["delimiter"])
                if count is None:
                    raise CommandError(error)
                self.print(f"... {int(count)} rows imported/updated")
