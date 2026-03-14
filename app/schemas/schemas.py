from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


# Service schemas
class ServiceCreate(BaseModel):
    name: str
    provider: str
    description: Optional[str] = None

class ServiceResponse(BaseModel):
    id: int
    name: str
    provider: str
    description: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Daily Cost schemas
class DailyCostCreate(BaseModel):
    service_id: int
    date: datetime
    amount: float
    usage_hours: Optional[float] = 24.0

class DailyCostResponse(BaseModel):
    id: int
    service_id: int
    date: datetime
    amount: float
    usage_hours: float
    created_at: datetime

    class Config:
        from_attributes = True


# Anomaly schemas
class AnomalyResponse(BaseModel):
    id: int
    service_id: int
    date: datetime
    expected_amount: float
    actual_amount: float
    spike_percentage: float
    root_cause: str
    severity: str
    created_at: datetime

    class Config:
        from_attributes = True


# Forecast schemas
class ForecastResponse(BaseModel):
    service_name: str
    provider: str
    current_month_spent: float
    predicted_next_month: float
    trend: str
    percentage_change: float


# Suggestion schemas
class SuggestionResponse(BaseModel):
    id: int
    service_id: int
    suggestion_text: str
    potential_savings: float
    priority: str
    created_at: datetime

    class Config:
        from_attributes = True


# Waste Score schema
class WasteScoreResponse(BaseModel):
    service_name: str
    provider: str
    waste_score: float
    reason: str
    potential_savings: float