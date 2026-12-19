# ----------------------------------------------------------------------
# Service command
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import argparse

# NOC modules
from noc.core.management.base import BaseCommand
from noc.core.service.loader import get_service
from noc.core.text import format_table


class Command(BaseCommand):
    def add_arguments(self, parser: argparse.ArgumentParser) -> None:
        parser.add_argument("services", nargs=argparse.REMAINDER, help="Service names")

    def handle(self, services: list[str] | None = None, *args, **options) -> None:
        service = get_service()

        out = [["Service", "ID", "Address"]]
        for sn in services:
            service.dcs.resolve_sync(sn)
            for svc_id, address in service.dcs.iter_resolver_services(sn):
                out.append([sn, svc_id, address])
        self.stdout.write(format_table([0, 0, 0, 0, 0], out) + "\n")
