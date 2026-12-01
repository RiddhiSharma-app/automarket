import logging
from datetime import datetime, timedelta

from app.core.config import settings
from app.core.db import SessionLocal
from app.models.listing import Listing
from app.models.price_alert import PriceAlert
from app.models.price_history import PriceHistory
from app.models.user import User
from app.services.email_service import send_price_drop_email

logger = logging.getLogger("automarket.worker.alerts")


def check_price_alerts(db=None):
    own_session = db is None
    if own_session:
        db = SessionLocal()

    sent = 0
    try:
        alerts = db.query(PriceAlert).filter(PriceAlert.is_active == True).all()  # noqa: E712
        logger.info("Checking %d active price alerts", len(alerts))

        for alert in alerts:
            listing = db.query(Listing).get(alert.listing_id)
            if listing is None or listing.status != "active":
                alert.is_active = False
                continue

            latest = (
                db.query(PriceHistory)
                .filter(PriceHistory.listing_id == listing.id)
                .order_by(PriceHistory.changed_at.desc())
                .first()
            )
            current_price = latest.price if latest else listing.price

            if alert.last_seen_price and current_price < alert.last_seen_price:
                if alert.target_price is None or current_price <= alert.target_price:
                    user = db.query(User).get(alert.user_id)
                    if user and user.is_active:
                        send_price_drop_email(
                            user.email, listing, alert.last_seen_price, current_price
                        )
                        alert.last_notified_at = datetime.utcnow()
                        sent += 1

            alert.last_seen_price = current_price

        db.commit()
        logger.info("Price alert run complete, %d emails sent", sent)
        return sent
    finally:
        if own_session:
            db.close()


def run_and_reschedule():
    try:
        check_price_alerts()
    except Exception:
        logger.exception("Price alert check failed")
    finally:
        _schedule_next()


def _schedule_next():
    from redis import Redis
    from rq import Queue

    q = Queue("alerts", connection=Redis.from_url(settings.REDIS_URL))
    q.enqueue_in(timedelta(minutes=settings.ALERT_CHECK_INTERVAL_MINUTES), run_and_reschedule)
