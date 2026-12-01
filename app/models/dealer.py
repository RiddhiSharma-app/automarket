from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Integer, Numeric, String
from sqlalchemy.orm import relationship

from app.core.db import Base


class Dealer(Base):
    __tablename__ = "dealers"

    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    slug = Column(String(220), unique=True)
    email = Column(String(255), nullable=False)
    phone = Column(String(50))
    address = Column(String(255))
    city = Column(String(100))
    postcode = Column(String(10))
    rating = Column(Numeric(2, 1))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    listings = relationship("Listing", back_populates="dealer")
    leads = relationship("Lead", back_populates="dealer")
    users = relationship("User", back_populates="dealer")

    def __repr__(self):
        return f"<Dealer {self.id} {self.name}>"
