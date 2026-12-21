# ----------------------------------------------------------------------
# TTSystem loader
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.models.project import Project as ProjectModel

from ..models.project import Project
from .base import BaseLoader


class ProjectLoader(BaseLoader):
    name = "project"
    model = ProjectModel
    data_model = Project
