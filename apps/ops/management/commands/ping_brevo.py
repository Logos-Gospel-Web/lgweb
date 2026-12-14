from urllib import request
import json
import smtplib
from email.message import EmailMessage

from django.core.management.base import BaseCommand

from packages.core import config

_smtp_server = 'smtp-relay.brevo.com'
_smtp_port = 587
_sender_name = 'Contact'
_subject = 'Ping'
_content = 'This is a ping email.'


def _send_ping_email_through_api():
    api_key = config.brevo_api_key()
    target_email = config.brevo_ping_target()
    if not api_key or not target_email:
        return

    headers = {
        'accept': 'application/json',
        'content-type': 'application/json',
        'api-key': api_key,
    }
    data = json.dumps({
        'sender': {
            'name': _sender_name,
            'email': config.contact_email(),
        },
        'to': [{'email': target_email}],
        'subject': _subject,
        'textContent': _content,
    }).encode()
    req = request.Request('https://api.brevo.com/v3/smtp/email', headers=headers, data=data)
    with request.urlopen(req) as res:
        res.read()


def _send_ping_email_through_smtp():
    smtp_key = config.brevo_smtp_key()
    target_email = config.brevo_ping_target()
    if not smtp_key or not target_email:
        return

    msg = EmailMessage()
    msg["Subject"] = _subject
    msg["From"] = config.contact_email()
    msg["To"] = target_email
    msg.set_content(_content)

    with smtplib.SMTP(_smtp_server, _smtp_port) as server:
        server.starttls()
        server.login(config.brevo_smtp_login(), smtp_key)
        server.send_message(msg)


class Command(BaseCommand):
    help = "Ping Brevo to prevent key deactivation"

    def handle(self, *args, **options):
        _send_ping_email_through_api()
        _send_ping_email_through_smtp()
