from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.core.db import Base


class Listing(Base):
    __tablename__ = "listings"

    id = Column(Integer, primary_key=True)
    dealer_id = Column(Integer, ForeignKey("dealers.id"), nullable=False)
    title = Column(String(255), nullable=False)
    make = Column(String(50), nullable=False, index=True)
    model = Column(String(80), nullable=False)
    variant = Column(String(100))
    year = Column(Integer, nullable=False, index=True)
    price = Column(Integer, nullable=False, index=True)
    mileage = Column(Integer)
    fuel_type = Column(String(30))
    transmission = Column(String(30))
    body_type = Column(String(30))
    colour = Column(String(30))
    city = Column(String(100))
    postcode = Column(String(10))
    description = Column(Text)
    status = Column(String(20), nullable=False, default="active", server_default="active")
    views = Column(Integer, nullable=False, default=0, server_default="0")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)

    dealer = relationship("Dealer", back_populates="listings")
    images = relationship(
        "ListingImage", back_populates="listing", order_by="ListingImage.position"
    )
    price_history = relationship("PriceHistory", back_populates="listing")
    leads = relationship("Lead", back_populates="listing")

    @property
    def is_active(self):
        return self.status == "active"
