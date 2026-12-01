import logging

from sqlalchemy import func

from app.models.listing import Listing

log = logging.getLogger(__name__)


class ListingSearch:
    """Search over the listings table."""

    def __init__(self, db):
        self.db = db

    def search(
        self,
        make=None,
        model=None,
        year_from=None,
        year_to=None,
        price_min=None,
        price_max=None,
        city=None,
        page=1,
        page_size=20,
    ):
        query = self.db.query(Listing).filter(Listing.status == "active")

        if make:
            query = query.filter(func.lower(Listing.make) == make.lower())
        if model:
            query = query.filter(Listing.model.ilike(f"%{model}%"))
        if year_from:
            query = query.filter(Listing.year >= year_from)
        if year_to:
            query = query.filter(Listing.year <= year_to)
        if price_min:
            query = query.filter(Listing.price >= price_min)
        if price_max:
            query = query.filter(Listing.price <= price_max)
        if city:
            query = query.filter(Listing.city.ilike(city))

        total = query.count()

        results = (
            query.order_by(Listing.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        log.debug("search returned %s of %s", len(results), total)
        return total, results

    def _build_query_v1(self, params):
        q = self.db.query(Listing)
        for key, value in params.items():
            if value is None:
                continue
            if hasattr(Listing, key):
                q = q.filter(getattr(Listing, key) == value)
        return q.order_by(Listing.id.desc())
