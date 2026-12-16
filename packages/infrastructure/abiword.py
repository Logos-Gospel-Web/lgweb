from http.client import HTTPConnection, HTTPException, HTTPSConnection
from pathlib import Path
from urllib.parse import urlparse

from django.core.files.uploadedfile import UploadedFile

from packages.core import config

_SUPPORTED_EXTENSIONS = {'doc', 'docx'}


def convert_document_to_html(uploaded_file: UploadedFile) -> str | None:
    base_url = config.abiword_url()
    if not base_url:
        return None

    extension = Path(uploaded_file.name).suffix.lower().lstrip('.')
    if extension not in _SUPPORTED_EXTENSIONS:
        return None

    connection = None
    try:
        parsed_url = urlparse(base_url)
        if parsed_url.scheme not in {'http', 'https'} or not parsed_url.hostname:
            return None

        connection_class = (
            HTTPSConnection if parsed_url.scheme == 'https' else HTTPConnection
        )
        path = f"{parsed_url.path.rstrip('/')}/cgi-bin/convert"
        connection = connection_class(
            parsed_url.hostname,
            parsed_url.port,
            timeout=config.abiword_timeout(),
        )
        connection.putrequest('POST', path)
        connection.putheader('Content-Type', 'application/octet-stream')
        connection.putheader('Content-Length', str(uploaded_file.size))
        connection.putheader('X-File-Extension', extension)
        connection.putheader('Connection', 'close')
        connection.endheaders()
        for chunk in uploaded_file.chunks():
            connection.send(chunk)

        response = connection.getresponse()
        if response.status != 200:
            return None

        html = response.read()
        if not html:
            return None
        return html.decode('utf-8')
    except (OSError, HTTPException, UnicodeDecodeError, ValueError):
        return None
    finally:
        if connection is not None:
            connection.close()
