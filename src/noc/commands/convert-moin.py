# ---------------------------------------------------------------------
# Import MoinMoin wiki data to NOC KB
# USAGE:
# python manage.py convert-moin [--encoding=charset] [--language=lang] [--tags=<taglist>] <path to moin data/ >
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import argparse
import datetime as dt
import gc
import re
import sys
from pathlib import Path

# NOC modules
from noc.aaa.models.user import User
from noc.core.comp import smart_text
from noc.core.management.base import BaseCommand
from noc.kb.models.kbentry import KBEntry
from noc.kb.models.kbentryattachment import KBEntryAttachment
from noc.main.models.databasestorage import database_storage
from noc.main.models.language import Language

rx_hexseq = re.compile(r"\(((?:[0-9a-f][0-9a-f])+)\)")


class Command(BaseCommand):
    help = "Import MoinMoin wiki into NOC KB"

    def add_arguments(self, parser: argparse.ArgumentParser) -> None:
        (
            parser.add_argument(
                "-e", "--encoding", dest="encoding", default="utf-8", help="Encoding"
            ),
        )
        (
            parser.add_argument(
                "-l", "--language", dest="language", default="English", help="Wiki Language"
            ),
        )
        (parser.add_argument("-t", "--tags", dest="tags", help="Tags"),)
        parser.add_argument("args", nargs=argparse.REMAINDER, help="List of convert pages")

    def handle(self, *args, **options):
        self.encoding = options["encoding"]
        self.pages = Path(args[0]) / "pages"
        self.user = User.objects.order_by("id")[0]  # Get first created user as owner
        self.language = Language.objects.get(name=options["language"])
        # Find category
        self.tags = options["tags"]
        oc = len(gc.get_objects())
        for p in self.pages.iterdir():
            self.convert_page(p.name)
            gc.collect()
            new_oc = len(gc.get_objects())
            self.out(f"{int(new_oc - oc)} leaked objects\n")
            oc = new_oc

    #
    # Progress output
    #

    def out(self, s):
        if isinstance(s, str):
            sys.stdout.write(s.encode("utf-8"))
        else:
            sys.stdout.write(smart_text(s, encoding=self.encoding).encode())
        sys.stdout.flush()

    #
    # Convert single MoinMoin page
    #

    def convert_page(self, page):
        # Convert (hex) sequences to unicode
        def convert_hexseq(m):
            seq = m.group(1)
            r = []
            while seq:
                c = seq[:2]
                seq = seq[2:]
                r += chr(int(c, 16))
            r = "".join(r)
            return smart_text(r, encoding=self.encoding)

        root = self.pages / page
        name = rx_hexseq.sub(convert_hexseq, page)
        self.out(f"Converting {page} ({name})...")
        # Find current revisions
        current_path = root / "current"
        if not current_path.exists():
            return  # Return on incomplete pages
        with current_path.open() as f:
            current = f.read().split()  # noqa: F841
        # Write all revisions
        kbe = None
        revisions = sorted(p.name for p in (root / "revisions").iterdir())
        for rev in revisions:
            rev_path = root / "revisions" / rev
            with rev_path.open() as f:
                body = self.convert_body(smart_text(f.read(), encoding=self.encoding))
            mtime = dt.datetime.fromtimestamp(rev_path.stat().st_mtime)  # Revision time
            if kbe is None:
                kbe = KBEntry(
                    subject=name, body=body, language=self.language, markup_language="Creole"
                )
                kbe.save(
                    user=self.user, timestamp=mtime
                )  # Revision history will be populated automatically
                if self.tags:
                    kbe.tags = self.tags
                    kbe.save(user=self.user, timestamp=mtime)
            else:
                kbe.body = body
                kbe.save(
                    user=self.user, timestamp=mtime
                )  # Revision history will be populated automatically
        self.out(f"... {len(revisions)} revisions\n")
        if kbe is None:
            return  # Return when no revisions found
        # Write all attachments
        attachments_root = root / "attachments"
        if attachments_root.is_dir():
            for a_p in attachments_root.iterdir():
                a = a_p.name
                self.out(f"     {a}...")
                mtime = dt.datetime.fromtimestamp(a_p.stat().st_mtime)  # Attach modification time
                with a_p.open() as f:
                    dbs_path = f"/kb/{int(kbe.id)}/{a}"
                    database_storage.save(dbs_path, f)
                    # Correct mtime
                    database_storage.set_mtime(dbs_path, mtime)
                KBEntryAttachment(kb_entry=kbe, name=a, file=dbs_path).save()
                self.out("...done\n")

    #
    # Convert MoinMoin syntax to Creole
    #

    def convert_body(self, body):
        return body
