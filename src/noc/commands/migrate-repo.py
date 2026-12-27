#!./bin/python
# ----------------------------------------------------------------------
# migrate-repo
# Migrate HG repo to GridVCS
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import datetime as dt
import subprocess
import sys
from pathlib import Path

# Third-party modules
from django.db import connection

# NOC modules
from noc.config import config
from noc.core.gridvcs.manager import GridVCS

HG = config.path.vcs_path
REPO = config.path.repo


def get_hg_revisions(path):
    p = subprocess.Popen(
        [HG, "log", "--template", "{rev} {date}\n", path], stdout=subprocess.PIPE, cwd=REPO
    )
    s = []
    for line in p.stdout:
        line = line.strip()
        if not line:
            continue
        rev, date = line.split()
        if "-" in date:
            date, _r = date.split("-", 1)
        s.append((rev, dt.datetime.fromtimestamp(float(date))))
    s.reverse()
    return s


def get_hg_revision(path, revision):
    p = subprocess.Popen([HG, "cat", "-r", revision, path], stdout=subprocess.PIPE, cwd=REPO)
    assert p.stdout is not None
    return p.stdout.read()


def get_hg_files():
    p = subprocess.Popen([HG, "locate"], stdout=subprocess.PIPE, cwd=REPO)
    assert p.stdout is not None
    return [l.strip() for l in p.stdout.readlines()]


def import_file(repo, id, path) -> None:
    print(f"Imporing {path}:")
    for rev, date in get_hg_revisions(path):
        print(f"r{rev} ")
        data = get_hg_revision(path, rev)
        GRIDVCS.put(id, data, ts=date)
    print()


def migrate_dns() -> None:
    files = {Path(f).name: f for f in get_hg_files()}
    c = connection.cursor()
    c.execute("SELECT id, name FROM dnszone")
    for id, name in c:
        if name in files:
            import_file("dns", id, files[name])


def migrate_config() -> None:
    files = set(get_hg_files())
    c = connection.cursor()
    c.execute("SELECT id, repo_path FROM managedobject")
    for id, path in c:
        if path in files:
            import_file("config", id, path)


if __name__ == "__main__":
    repo = sys.argv[1]
    assert repo in ["dns", "config"]
    REPO = f"{REPO}/{repo}"
    if not Path(REPO).is_dir():
        sys.exit(0)
    if repo == "dns":
        GRIDVCS = GridVCS("dnszone")
        migrate_dns()
    elif repo == "config":
        GRIDVCS = GridVCS("config")
        migrate_config()
