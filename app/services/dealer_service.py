import re
from datetime import datetime

from app.models.dealer import Dealer
from app.models.lead import Lead
from app.models.listing import Listing


def _slugify(text):
    text = text.lower()
    text = re.sub(r"[^\w\s-]", "", text)
    return re.sub(r"[-\s]+", "-", text).strip("-_")


def get_dealer(db, dealer_id):
    return db.query(Dealer).filter(Dealer.id == dealer_id).first()


def list_dealers(db, city=None, skip=0, limit=50):
    q = db.query(Dealer).filter(Dealer.is_active == True)  # noqa: E712
    if city:
        q = q.filter(Dealer.city == city)
    return q.order_by(Dealer.name).offset(skip).limit(limit).all()


def create_dealer(db, name, email, city=None, postcode=None, phone=None):
    dealer = Dealer(
        name=name,
        slug=_slugify(name),
        email=email,
        city=city,
        postcode=postcode,
        phone=phone,
    )
    db.add(dealer)
    db.commit()
    db.refresh(dealer)
    return dealer


def get_dealer_listings(db, dealer_id, status="active"):
    q = db.query(Listing).filter(Listing.dealer_id == dealer_id)
    if status:
        q = q.filter(Listing.status == status)
    return q.order_by(Listing.created_at.desc()).all()


def get_dashboard_stats(db, dealer_id):
    listings = db.query(Listing).filter(Listing.dealer_id == dealer_id).all()
    leads = db.query(Lead).filter(Lead.dealer_id == dealer_id).all()

    active = []
    sold = []
    withdrawn = []
    total_views = 0
    stock_by_make = {}
    for listing in listings:
        total_views += listing.views or 0
        if listing.status == "active":
            active.append(listing)
            stock_by_make[listing.make] = stock_by_make.get(listing.make, 0) + 1
        elif listing.status == "sold":
            sold.append(listing)
        elif listing.status == "withdrawn":
            withdrawn.append(listing)

    total_price = 0
    for listing in active:
        total_price += listing.price
    average_price = round(total_price / len(active), 2) if active else 0

    now = datetime.utcnow()
    leads_this_month = 0
    leads_by_status = {}
    leads_per_listing = {}
    for lead in leads:
        if lead.created_at.year == now.year and lead.created_at.month == now.month:
            leads_this_month += 1
        leads_by_status[lead.status] = leads_by_status.get(lead.status, 0) + 1
        leads_per_listing[lead.listing_id] = leads_per_listing.get(lead.listing_id, 0) + 1

    listings_with_price_drops = 0
    for listing in active:
        history = sorted(listing.price_history, key=lambda h: h.changed_at)
        if len(history) > 1 and history[-1].price < history[0].price:
            listings_with_price_drops += 1

    top = sorted(active, key=lambda l: leads_per_listing.get(l.id, 0), reverse=True)[:5]
    top_listings = []
    for listing in top:
        top_listings.append(
            {
                "id": listing.id,
                "title": listing.title,
                "price": listing.price,
                "views": listing.views,
                "leads": leads_per_listing.get(listing.id, 0),
            }
        )

    conversion_rate = 0.0
    if len(listings) > 0:
        conversion_rate = round(len(sold) / len(listings) * 100, 1)

    return {
        "dealer_id": dealer_id,
        "total_listings": len(listings),
        "active_listings": len(active),
        "sold_listings": len(sold),
        "withdrawn_listings": len(withdrawn),
        "total_views": total_views,
        "average_price": average_price,
        "total_leads": len(leads),
        "leads_this_month": leads_this_month,
        "leads_by_status": leads_by_status,
        "conversion_rate": conversion_rate,
        "listings_with_price_drops": listings_with_price_drops,
        "stock_by_make": stock_by_make,
        "top_listings": top_listings,
    }
