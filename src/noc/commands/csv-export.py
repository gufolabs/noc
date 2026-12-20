# ---------------------------------------------------------------------
# Export model to CSV
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import argparse
import sys

# Third-party modules
from django.apps import apps

# NOC modules
from noc.core.csvutils import csv_export
from noc.core.management.base import BaseCommand
from noc.core.mongo.connection import connect
from noc.models import load_models
from noc.sa.models.managedobject import ManagedObject  # noqa: F401


class Command(BaseCommand):
    help = "Export model to CSV"

    def add_arguments(self, parser: argparse.ArgumentParser) -> None:
        (
            parser.add_argument(
                "-t",
                "--template",
                dest="template",
                action="store_true",
                default=False,
                help="dump only header row",
            ),
        )
        parser.add_argument("args", nargs=argparse.REMAINDER, help="List of extractor names")

    def _usage(self) -> None:
        self.print("Usage:")
        self.print(f"{sys.argv[0]} csv-export [-t] <model>")
        self.print("Where <model> is one of:")
        load_models()
        for m in apps.get_models():
            t = m._meta.db_table
            app, model = t.split("_", 1)
            self.print(f"{app}.{model}")
        sys.exit(1)

    def get_queryset(self, model, args):
        if not args:
            return model.objects.all()
        q = {}
        for a in args:
            if "=" in a:
                k, v = a.split("=", 1)
                q[k] = v
        return model.objects.filter(**q)

    def handle(self, *args, **options) -> None:
        connect()
        if len(args) < 1:
            self._usage()
        r = args[0].split(".")
        if len(r) != 2:
            self._usage()
        app, model = r
        load_models()
        m = apps.get_model(app, model)
        if not m:
            self._usage()
        self.print(
            csv_export(
                m, queryset=self.get_queryset(m, args[1:]), first_row_only=options.get("template")
            )
        )
