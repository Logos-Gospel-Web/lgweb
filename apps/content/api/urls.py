from django.urls import path

from .endpoints import (
    copy_doc_api,
    edit_url_api,
    get_preview_link,
    import_doc_api,
    upload_doc_image_api,
)

urlpatterns = [
    path('document/image', upload_doc_image_api),
    path('document/import', import_doc_api),
    path('document/copy', copy_doc_api),
    path('preview', get_preview_link),
    path('edit-url', edit_url_api),
]
