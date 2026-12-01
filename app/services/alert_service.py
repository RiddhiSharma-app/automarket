from app.models.price_alert import PriceAlert


def create_alert(db, user, listing, target_price=None):
    existing = (
        db.query(PriceAlert)
        .filter(
            PriceAlert.user_id == user.id,
            PriceAlert.listing_id == listing.id,
            PriceAlert.is_active == True,  # noqa: E712
        )
        .first()
    )
    if existing:
        if target_price is not None:
            existing.target_price = target_price
            db.commit()
            db.refresh(existing)
        return existing

    alert = PriceAlert(
        user_id=user.id,
        listing_id=listing.id,
        target_price=target_price,
        last_seen_price=listing.price,
        is_active=True,
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return alert


def get_user_alerts(db, user_id):
    return (
        db.query(PriceAlert)
        .filter(PriceAlert.user_id == user_id, PriceAlert.is_active == True)  # noqa: E712
        .order_by(PriceAlert.created_at.desc())
        .all()
    )


def delete_alert(db, alert):
    db.delete(alert)
    db.commit()
