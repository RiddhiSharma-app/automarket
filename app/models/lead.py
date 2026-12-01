from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.core.db import Base


class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True)
    listing_id = Column(Integer, ForeignKey("listings.id"), nullable=False)
    dealer_id = Column(Integer, ForeignKey("dealers.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    name = Column(String(200), nullable=False)
    email = Column(String(255), nullable=False)
    phone = Column(String(50))
    message = Column(Text)
    status = Column(String(20), default="new", server_default="new")
    crm_ref = Column(String(64))
    created_at = Column(DateTime, default=datetime.utcnow)

    listing = relationship("Listing", back_populates="leads")
    dealer = relationship("Dealer", back_populates="leads")
    user = relationship("User")
