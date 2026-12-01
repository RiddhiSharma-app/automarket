import logging

from app.models.lead import Lead
from app.models.listing import Listing

logger = logging.getLogger(__name__)


class LeadService:
    def __init__(self, db):
        self.db = db

    def create(self, data, user=None):
        listing = self.db.query(Listing).filter(Listing.id == data.listing_id).first()
        if listing is None or listing.status != "active":
            return None

        lead = Lead(
            listing_id=listing.id,
            dealer_id=listing.dealer_id,
            user_id=user.id if user else None,
            name=data.name,
            email=data.email,
            phone=data.phone,
            message=data.message,
            status="new",
        )
        self.db.add(lead)
        self.db.commit()
        self.db.refresh(lead)
        logger.info("Lead %s created for listing %s", lead.id, listing.id)
        return lead

    def attach_crm_reference(self, lead, crm_ref):
        lead.crm_ref = crm_ref
        self.db.commit()
        self.db.refresh(lead)
        return lead

    def for_dealer(self, dealer_id, status=None):
        q = self.db.query(Lead).filter(Lead.dealer_id == dealer_id)
        if status:
            q = q.filter(Lead.status == status)
        return q.order_by(Lead.created_at.desc()).all()

    def get(self, lead_id):
        return self.db.query(Lead).get(lead_id)

    def update_status(self, lead, status):
        lead.status = status
        self.db.commit()
        self.db.refresh(lead)
        return lead
