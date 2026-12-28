# ---------------------------------------------------------------------
# Image Store
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.http import HttpRequest, HttpResponse

# NOC modules
from noc.core.i18n import t
from noc.core.mime import _R_CONTENT_TYPE
from noc.models.imagestore import ImageStore
from noc.services.web.base.extdocapplication import ExtDocApplication, api


class ImageStoreApplication(ExtDocApplication):
    title = t("app-title-imagestore")
    model = ImageStore
    menu = [t("app-group-setup"), t("nav-imagestore")]
    query_fields = ["name__icontains"]

    def field_content_type(self, o: ImageStore):
        return o.get_content_type()

    def field_filename(self, o: ImageStore):
        return o.file.filename if o.file else None

    def set_file(self, files, o: ImageStore, file_attrs=None) -> bool:
        if "file" not in files:
            msg = "File is not set"
            raise ValueError(msg)
        file_attrs = file_attrs or {}
        file = files["file"]
        if file.content_type not in _R_CONTENT_TYPE:
            msg = "Unknown ContentType"
            raise ValueError(msg)
        ct = _R_CONTENT_TYPE[file.content_type]
        o.content_type = ct.value
        o.file.put(file.read(), content_type=file.content_type, filename=file_attrs.get("filename"))
        return True

    @api.get(r"^(?P<id>[0-9a-f]{24})/image/$", access="read")
    def api_image(self, request: HttpRequest, id) -> HttpResponse:
        o = self.get_object_or_404(ImageStore, id=id)
        return HttpResponse(o.file.read(), content_type=o.get_content_type())
