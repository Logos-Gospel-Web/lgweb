from django.http import HttpRequest
from ipware import get_client_ip

def get_request_ip(request: HttpRequest):
    return get_client_ip(request)[0] or ''
