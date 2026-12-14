from urllib import request, error
import json
import logging
from ..core import config

logger = logging.getLogger(__name__)

def send_contact_notification(contact_id, base_url, name, email, comment):
    api_key = config.brevo_api_key()
    if not api_key:
        return False

    data = {
        'to': [{'email': x} for x in config.contact_form_recipients()],
        'templateId': config.contact_form_template_id(),
    }
    headers = {
        'accept': 'application/json',
        'content-type': 'application/json',
        'api-key': api_key,
    }

    body = json.dumps({
        **data,
        'params': {
            'CONTACT_ID': contact_id,
            'BASE_URL': base_url,
            'NAME': name,
            'EMAIL': email,
            'CONTENT': 'TRUNCATED' if len(comment) > 10_000 else comment,
        },
    })

    try:
        req = request.Request('https://api.brevo.com/v3/smtp/email', headers=headers, data=body.encode())
        with request.urlopen(req) as resp:
            return resp.status < 300
    except (error.HTTPError, error.URLError) as e:
        logger.error(f"Something went wrong: {e}")
        logger.error("Detailed traceback capture:", exc_info=True)
        return False