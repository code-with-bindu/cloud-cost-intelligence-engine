from datetime import datetime

from sqlalchemy import (Column, DateTime, Float, ForeignKey, Index, Integer,
                        String)
from sqlalchemy.orm import relationship

from app.database import Base


class Service(Base):
    __tablename__ = "services"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    provider = Column(String, nullable=False)
    description = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

    costs = relationship("DailyCost", back_populates="service")


class DailyCost(Base):
    __tablename__ = "daily_costs"

    id = Column(Integer, primary_key=True, index=True)
    service_id = Column(Integer, ForeignKey("services.id"))
    date = Column(DateTime, nullable=False)
    amount = Column(Float, nullable=False)
    usage_hours = Column(Float, default=24.0)
    created_at = Column(DateTime, default=datetime.utcnow)

    service = relationship("Service", back_populates="costs")

    __table_args__ = (
        Index("idx_service_date", "service_id", "date"),
    )


class Anomaly(Base):
    __tablename__ = "anomalies"

    id = Column(Integer, primary_key=True, index=True)
    service_id = Column(Integer, ForeignKey("services.id"))
    date = Column(DateTime, nullable=False)
    expected_amount = Column(Float, nullable=False)
    actual_amount = Column(Float, nullable=False)
    spike_percentage = Column(Float, nullable=False)
    root_cause = Column(String)
    severity = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    service = relationship("Service")


class Suggestion(Base):
    __tablename__ = "suggestions"

    id = Column(Integer, primary_key=True, index=True)
    service_id = Column(Integer, ForeignKey("services.id"))
    suggestion_text = Column(String, nullable=False)
    potential_savings = Column(Float, nullable=False)
    priority = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    service = relationship("Service")