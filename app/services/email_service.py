import logging

from app.core.config import settings

logger = logging.getLogger("automarket.email")

SENT_EMAILS = []


def _fmt_price(p):
    return "£" + "{:,}".format(int(p))


def send_email(to, subject, body):
    # outbound email goes through the logger until the SES integration is done
    logger.info("EMAIL from=%s to=%s subject=%r", settings.EMAIL_FROM, to, subject)
    logger.debug(body)
    SENT_EMAILS.append({"to": to, "subject": subject})
    if len(SENT_EMAILS) > 500:
        del SENT_EMAILS[:250]
    return True


def send_price_drop_email(to, listing, old_price, new_price):
    subject = f"Price drop: {listing.title} now {_fmt_price(new_price)}"
    body = (
        f"Good news!\n\n"
        f"The {listing.title} you are watching has dropped from "
        f"{_fmt_price(old_price)} to {_fmt_price(new_price)}.\n\n"
        f"View it here: {settings.SITE_URL}/listings/{listing.id}\n\n"
        f"The AutoMarket team"
    )
    return send_email(to, subject, body)
