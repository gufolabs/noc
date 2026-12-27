# ----------------------------------------------------------------------
# Extract/Transfer/Load commands
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import argparse
import datetime as dt
import time
import yaml
from pathlib import Path

# Third-party modules
import orjson

# NOC modules
from noc.core.etl.loader.chain import LoaderChain
from noc.core.management.base import BaseCommand
from noc.core.mongo.connection import connect
from noc.models.remotesystem import RemoteSystem

CLEANUP_SAFE_FILES_COUNT = 3


class Command(BaseCommand):
    CONF = "etc/etl.yml"

    SUMMARY_MASK = "%20s | %8s | %8s | %8s\n"
    CONTROL_MESSAGE = """Summary of %s changes: %d, overload control number: %d\n"""

    def add_arguments(self, parser: argparse.ArgumentParser) -> None:
        parser.add_argument("--system", action="append", help="System to extract")
        subparsers = parser.add_subparsers(dest="cmd", required=True)
        # load command
        load_parser = subparsers.add_parser("load")
        load_parser.add_argument("system", help="Remote system name")
        load_parser.add_argument(
            "loaders", nargs=argparse.REMAINDER, help="List of extractor names"
        )
        # check command
        check_parser = subparsers.add_parser("check")
        check_parser.add_argument("system", help="Remote system name")
        # diff command
        diff_parser = subparsers.add_parser("diff")
        diff_parser.add_argument("system", help="Remote system name")
        diff_parser.add_argument(
            "--summary", action="store_true", default=False, help="Show only summary"
        )
        diff_parser.add_argument(
            "--control-default",
            action="store",
            type=int,
            default=0,
            help="Default control number in summary object",
        )
        diff_parser.add_argument(
            "--control-dict", type=str, help="Dictionary of control numbers in summary object"
        )
        diff_parser.add_argument("diffs", nargs=argparse.REMAINDER, help="List of extractor names")
        db_diff = subparsers.add_parser("db-diff", help="Compare ETL and database state")
        db_diff.add_argument("--extractor", required=False, default="managedobject")
        db_diff.add_argument("--fields", help="List fields for compare", required=False)
        db_diff.add_argument("system", help="Remote system name")
        # extract command
        extract_parser = subparsers.add_parser("extract")
        extract_parser.add_argument(
            "--quiet", action="store_true", default=False, help="Remote system name"
        )
        extract_parser.add_argument(
            "--incremental", action="store_true", default=False, help="Incremental extracting"
        )
        extract_parser.add_argument("--checkpoint", required=False)
        extract_parser.add_argument("system", help="Remote system name")
        extract_parser.add_argument(
            "extractors", nargs=argparse.REMAINDER, help="List of extractor names"
        )
        # clean command
        clean_parser = subparsers.add_parser("clean")
        clean_parser.add_argument("--files", type=int, help="Files count")
        clean_parser.add_argument("--ttl", type=int, help="TTL by days")
        clean_parser.add_argument(
            "--approve", dest="dry_run", action="store_false", help="Apply changes"
        )
        clean_parser.add_argument("system", help="Remote system name")
        clean_parser.add_argument(
            "extractors", nargs=argparse.REMAINDER, help="List of extractor names"
        )

    def get_config(self):
        with Path(self.CONF).open() as f:
            return yaml.safe_load(f)

    def handle(self, cmd: str, *args, **options) -> None:
        connect()
        getattr(self, f"handle_{cmd.replace('-', '_')}")(*args, **options)

    def handle_load(self, *args, **options) -> None:
        remote_system = RemoteSystem.get_by_name(options["system"])
        if not remote_system:
            self.die(f"Invalid remote system: {options['system']}")
        remote_system.load(options.get("loaders", []), quiet=options.get("quiet", False))
        if remote_system.load_error:
            self.die(remote_system.load_error)

    def handle_extract(self, *args, **options) -> None:
        remote_system = RemoteSystem.get_by_name(options["system"])
        if not remote_system:
            self.die(f"Invalid remote system: {options['system']}")
        remote_system.extract(
            options.get("extractors", []),
            quiet=options.get("quiet", False),
            incremental=options.get("incremental", False),
            checkpoint=options.get("checkpoint"),
        )
        if remote_system.extract_error:
            self.die(remote_system.extract_error)

    def handle_check(self, *args, **options) -> None:
        remote_system = RemoteSystem.get_by_name(options["system"])
        if not remote_system:
            self.die(f"Invalid remote system: {options['system']}")
        n_errors, _ = remote_system.check(out=self.stdout)
        if n_errors:
            self.die(f"Remote system check finished with {n_errors} error(s)")

    def handle_diff(self, summary: bool = False, *args, **options) -> None:
        remote_system = RemoteSystem.get_by_name(options["system"])
        if not remote_system:
            self.die(f"Invalid remote system: {options['system']}")

        diffs = set(options.get("diffs", []))
        if summary:
            self.stdout.write(self.SUMMARY_MASK % ("Loader", "New", "Updated", "Deleted"))
        control_dict = {}
        if options["control_dict"]:
            try:
                control_dict = orjson.loads(options["control_dict"])
            except ValueError as e:
                self.die(f"Failed to parse JSON: {e} in {options['control_dict']}")
            except TypeError as e:
                self.die(f"Failed to parse JSON: {e} in {options['control_dict']}")
        chain = remote_system.get_loader_chain()
        for ldr in chain:
            if diffs and ldr.name not in diffs:
                continue
            if summary:
                i, u, d = ldr.check_diff_summary()
                control_num = control_dict.get(ldr.name, options["control_default"])
                self.stdout.write(self.SUMMARY_MASK % (ldr.name, i, u, d))
                if control_num:
                    if sum([i, u, d]) >= control_num:
                        self.stdout.write(
                            self.CONTROL_MESSAGE % (ldr.name, sum([i, u, d]), control_num)
                        )
                        self.stderr.write(
                            self.CONTROL_MESSAGE % (ldr.name, sum([i, u, d]), control_num)
                        )
                        n_errors = 1
                        break
            else:
                ldr.check_diff()
        else:
            n_errors = 0
        if n_errors:
            self.die("Diff check failed: changes exceed control limits")

    def iter_db(self, db_objects, model):
        for d in db_objects:
            d["id"] = d["remote_id"]
            # @todo Fix required fields, perhaps pyDantic alias
            if "object_profile_id" in d:
                d["object_profile"] = d["object_profile_id"]
            if "administrative_domain_id" in d:
                d["administrative_domain"] = d["administrative_domain_id"]
            yield model(**d)

    def handle_db_diff(self, *args, **options) -> None:
        # NOC modules
        from noc.models.managedobject import ManagedObject

        remote_system = RemoteSystem.get_by_name(options["system"])
        if not remote_system:
            self.die(f"Invalid remote system: {options['system']}")
        loader = options["extractor"]
        include_fields = None
        if options.get("fields"):
            include_fields = set(options["fields"].split(","))
        chain = LoaderChain(remote_system)
        line = chain.get_loader(loader)
        assert line.model is not None
        ls = line.get_new_state()
        if not ls:
            ls = line.get_current_state()
        iter_db = line.model.objects.filter(remote_system=remote_system)
        deleted_filter = {}
        if line.model is ManagedObject:
            # On delete ManagedObject is set is_managed False
            self.print("Apply is_managed filter")
            deleted_filter = set(
                iter_db.filter(is_managed=False).values_list("remote_id", flat=True)
            )
            iter_db = iter_db.filter(is_managed=True)
        for o, n in line.diff(
            line.iter_jsonl(ls),
            self.iter_db(iter_db.values().order_by("remote_id"), line.data_model),
            include_fields=include_fields,
        ):
            if o is None and n:
                self.print("New:", n.id, n.name)
            elif o and n is None:
                if deleted_filter and o.id in deleted_filter:
                    continue
                self.print("Deleted:", o.id, o.name)
            else:
                if o is None or n is None:
                    continue
                self.print(
                    "Changed:",
                    o.id,
                    o.name,
                    o.model_dump(include=include_fields),
                    n.model_dump(include=include_fields),
                )

    def handle_clean(
        self, files=None, ttl: int | None = None, dry_run: bool = True, *args, **options
    ) -> None:
        remote_system = RemoteSystem.get_by_name(options["system"])
        if not remote_system:
            self.die(f"Invalid remote system: {options['system']}")
        if files and files < CLEANUP_SAFE_FILES_COUNT:
            self.die("3 is minimal value to save file")

        deadline = None
        if ttl:
            today = dt.datetime.now()
            deadline = today - dt.timedelta(days=ttl)
            self.print(f"Cleaned files before: {deadline}")

        if not files and not deadline:
            self.die("Set one of policy setting (ttl or files")

        clean_paths = []

        extractors = set(options.get("extractors", []))
        chain = remote_system.get_loader_chain()
        for ldr in chain:
            if extractors and ldr.name not in extractors:
                continue
            if Path(ldr.archive_dir).is_dir():
                fn = sorted(
                    (
                        f.name
                        for f in Path(ldr.archive_dir).iterdir()
                        if ldr.rx_archive.match(f.name)
                    ),
                    reverse=True,
                )
            else:
                self.die("No archived dir")
            clean_files = []
            if files:
                # Protect last 3 files
                files = max(files, CLEANUP_SAFE_FILES_COUNT)
                clean_files = fn[files:]
            elif deadline:
                for f in fn:
                    if (
                        dt.datetime.strptime(f.split(".", 1)[0], "import-%Y-%m-%d-%H-%M-%S")
                        > deadline
                    ):
                        continue
                    clean_files.append(f)
                clean_files = sorted(clean_files, reverse=True)[CLEANUP_SAFE_FILES_COUNT:]
            if not clean_files:
                self.print("Nothing to remove. Continue...")
            else:
                clean_paths += [Path(ldr.archive_dir) / f for f in clean_files]
            self.print(f"Cleanup files ({len(clean_files)}):\n {'\n'.join(clean_files)} ")
        if not dry_run:
            self.print("Claimed data will be Loss..\n")
            for i in reversed(range(1, 10)):
                self.print(f"{int(i)}\n")
                time.sleep(1)
            for path in list(clean_paths):
                self.print(f"Clean {path}")
                path.unlink()
            self.print("# Done.")
