# ---------------------------------------------------------------------
# sa.groupaccess application
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.dateutils import humanize_distance
from noc.core.i18n import t
from noc.core.scheduler.job import Job
from noc.services.web.apps.sa.objectlist import ObjectListApplication


class GetNowApplication(ObjectListApplication):
    """
    sa.getnow application
    """

    title = t("app-title-getnow")
    menu = t("nav-getnow")
    icon = "icon_monitor"

    def instance_to_dict(self, o, fields=None) -> dict[str, Any]:
        job = Job.get_job_data(
            "discovery",
            jcls="noc.services.discovery.jobs.box.job.BoxDiscoveryJob",
            key=o.id,
            pool=o.pool.name,
        )
        last_update = o.config.get_revisions(reverse=True)
        if last_update:
            last_update = humanize_distance(last_update[0].ts)
        last_success = "--"
        last_status = None
        if job:
            last_success = humanize_distance(job["last"]) if "last" in job else "--"
            last_status = job.get("ls", None)
        return {
            "id": str(o.id),
            "name": o.name,
            "profile_name": o.profile.name,
            "last_success": last_success,
            "status": job["s"] if job else "--",
            "last_status": last_status,
            "last_update": last_update or None,
        }
