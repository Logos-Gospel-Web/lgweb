from django.urls import path

from .endpoints import (
    copy_document_api,
    edit_url_api,
    preview_link_api,
    import_document_api,
    upload_document_image_api,
)

urlpatterns = [
    path('document/image', upload_document_image_api),
    path('document/import', import_document_api),
    path('document/copy', copy_document_api),
    path('preview', preview_link_api),
    path('edit-url', edit_url_api),
]
