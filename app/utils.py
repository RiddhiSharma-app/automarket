import re
from datetime import datetime


def format_price(amount):
    if amount is None:
        return "POA"
    return "£{:,.0f}".format(amount)


def format_mileage(miles):
    if miles is None:
        return "Unknown"
    return "{:,} miles".format(int(miles))


def slugify(value):
    value = str(value).lower().strip()
    value = re.sub(r"[^a-z0-9\s-]", "", value)
    value = re.sub(r"[\s_-]+", "-", value)
    return value.strip("-")


def mileage_band(miles):
    if miles < 10000:
        return "Under 10,000"
    elif miles < 30000:
        return "10,000 - 30,000"
    elif miles < 60000:
        return "30,000 - 60,000"
    elif miles < 100000:
        return "60,000 - 100,000"
    return "Over 100,000"


def vehicle_age(year):
    return datetime.now().year - int(year)


def build_listing_title(year, make, model, variant=None):
    parts = [str(year), make, model]
    if variant:
        parts.append(variant)
    return " ".join(p.strip() for p in parts if p)


def paginate(query, page=1, per_page=20):
    if page < 1:
        page = 1
    items = query.limit(per_page).offset((page - 1) * per_page).all()
    total = query.order_by(None).count()
    return {"items": items, "total": total, "page": page, "per_page": per_page}
