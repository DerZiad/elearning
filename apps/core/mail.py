"""E-mail sending (confirmation codes, password recovery, corrections)."""
import logging

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template import loader

logger = logging.getLogger(__name__)


def send_email(infos, request=None):
    """Send ``infos['text']`` to ``infos['address']`` inside the letter template.

    ``infos`` keeps the original shape: ``{'address', 'subject', 'text'}``.
    """
    html = loader.get_template("letter/letter.html").render({"textcontent": infos["text"]})
    message = EmailMultiAlternatives(
        subject=infos["subject"],
        body=infos["text"],
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[infos["address"]],
    )
    message.attach_alternative(html, "text/html")
    try:
        message.send()
    except Exception:  # never break the user flow because the mail server is down
        logger.exception("Could not send e-mail to %s", infos["address"])
