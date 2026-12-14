import logging
import os
from email.mime.image import MIMEImage
from pathlib import Path

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string

from .models import AccessRequest

logger = logging.getLogger(__name__)

LOGO_CID = 'pesacore-logo'
LOGO_PATH = Path(__file__).resolve().parent / 'static' / 'public_site' / 'email' / 'logo-pesacore-header.png'


def _parse_emails(raw) -> list[str]:
    if isinstance(raw, str):
        return [e.strip() for e in raw.split(',') if e.strip()]
    return [str(e).strip() for e in (raw or []) if str(e).strip()]


def _team_recipients() -> list[str]:
    raw = os.environ.get('PUBLIC_SITE_NOTIFY_EMAILS', '') or getattr(
        settings, 'PUBLIC_SITE_NOTIFY_EMAILS', ''
    )
    return _parse_emails(raw)


def _team_cc() -> list[str]:
    raw = os.environ.get('PUBLIC_SITE_CC_EMAILS', '') or getattr(
        settings, 'PUBLIC_SITE_CC_EMAILS', ''
    )
    return _parse_emails(raw)


def _from_email() -> str:
    return getattr(settings, 'DEFAULT_FROM_EMAIL', 'PESACORE <no-reply@pesacore.ci>')


def _attach_logo(message: EmailMultiAlternatives) -> bool:
    if not LOGO_PATH.is_file():
        logger.warning('PESACORE email logo missing at %s', LOGO_PATH)
        return False
    with LOGO_PATH.open('rb') as fh:
        logo = MIMEImage(fh.read(), _subtype='png')
    logo.add_header('Content-ID', f'<{LOGO_CID}>')
    logo.add_header('Content-Disposition', 'inline', filename='logo-pesacore.png')
    message.attach(logo)
    return True


def _send_branded_email(
    *,
    subject: str,
    text_template: str,
    html_template: str,
    context: dict,
    to: list[str],
    cc: list[str] | None = None,
    reply_to: list[str] | None = None,
) -> None:
    ctx = {**context, 'logo_cid': LOGO_CID}
    text_body = render_to_string(text_template, ctx)
    html_body = render_to_string(html_template, ctx)
    message = EmailMultiAlternatives(
        subject=subject,
        body=text_body,
        from_email=_from_email(),
        to=to,
        cc=cc or [],
        reply_to=reply_to or [],
    )
    message.attach_alternative(html_body, 'text/html')
    message.mixed_subtype = 'related'
    _attach_logo(message)
    message.send(fail_silently=False)


def send_access_request_emails(request_obj: AccessRequest) -> None:
    context = {
        'req': request_obj,
        'full_name': f'{request_obj.first_name} {request_obj.last_name}'.strip(),
        'activities_label': ', '.join(request_obj.activities or []) if request_obj.activities else '',
    }

    try:
        _send_branded_email(
            subject=f'PESACORE — Demande reçue ({request_obj.reference})',
            text_template='public_site/emails/request_confirmation.txt',
            html_template='public_site/emails/request_confirmation.html',
            context=context,
            to=[request_obj.email],
        )
    except Exception:
        logger.exception('Failed to send access request confirmation to %s', request_obj.email)

    team = _team_recipients()
    if not team:
        logger.info('No PUBLIC_SITE_NOTIFY_EMAILS configured; skip team notification')
        return

    try:
        _send_branded_email(
            subject=f'[PESACORE] Nouvelle demande {request_obj.reference}',
            text_template='public_site/emails/request_notify.txt',
            html_template='public_site/emails/request_notify.html',
            context=context,
            to=team,
            cc=_team_cc(),
            reply_to=[request_obj.email] if request_obj.email else None,
        )
    except Exception:
        logger.exception('Failed to send team notification for %s', request_obj.reference)
