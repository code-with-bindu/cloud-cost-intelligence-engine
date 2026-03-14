from datetime import datetime, timedelta
from typing import List

from sqlalchemy.orm import Session

from app.models.models import DailyCost, Service


def calculate_forecast(service_id: int, db: Session):
    # Get last 60 days of costs
    sixty_days_ago = datetime.utcnow() - timedelta(days=60)
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)

    # Last month costs
    last_month_costs = db.query(DailyCost).filter(
        DailyCost.service_id == service_id,
        DailyCost.date >= sixty_days_ago,
        DailyCost.date < thirty_days_ago
    ).all()

    # Current month costs
    current_month_costs = db.query(DailyCost).filter(
        DailyCost.service_id == service_id,
        DailyCost.date >= thirty_days_ago
    ).all()

    if not current_month_costs:
        return None

    last_month_total = sum(c.amount for c in last_month_costs)
    current_month_total = sum(c.amount for c in current_month_costs)

    # Calculate daily average for current month
    days_so_far = len(current_month_costs)
    daily_average = current_month_total / days_so_far

    # Predict next month
    predicted_next_month = daily_average * 30

    # Calculate trend
    if last_month_total == 0:
        percentage_change = 0
        trend = "STABLE"
    else:
        percentage_change = ((predicted_next_month - last_month_total) / last_month_total) * 100
        if percentage_change > 10:
            trend = "INCREASING"
        elif percentage_change < -10:
            trend = "DECREASING"
        else:
            trend = "STABLE"

    service = db.query(Service).filter(Service.id == service_id).first()

    return {
        "service_name": service.name,
        "provider": service.provider,
        "current_month_spent": round(current_month_total, 2),
        "predicted_next_month": round(predicted_next_month, 2),
        "trend": trend,
        "percentage_change": round(percentage_change, 2)
    }