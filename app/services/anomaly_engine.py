from datetime import datetime, timedelta
from typing import List

from sqlalchemy.orm import Session

from app.models.models import Anomaly, DailyCost, Service


def calculate_average(amounts: List[float]) -> float:
    if not amounts:
        return 0
    return sum(amounts) / len(amounts)

def detect_anomalies(service_id: int, db: Session):
    # Get last 30 days of costs
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    costs = db.query(DailyCost).filter(
        DailyCost.service_id == service_id,
        DailyCost.date >= thirty_days_ago
    ).order_by(DailyCost.date).all()

    if len(costs) < 7:
        return []

    amounts = [c.amount for c in costs]
    average = calculate_average(amounts[:-1])

    if average == 0:
        return []

    anomalies_found = []
    latest_cost = costs[-1]
    spike_percentage = ((latest_cost.amount - average) / average) * 100

    if spike_percentage > 30:
        # Determine severity
        if spike_percentage > 100:
            severity = "CRITICAL"
        elif spike_percentage > 50:
            severity = "HIGH"
        else:
            severity = "MEDIUM"

        # Determine root cause
        day_of_week = latest_cost.date.strftime("%A")
        if latest_cost.usage_hours < 12:
            root_cause = f"Low usage hours ({latest_cost.usage_hours}hrs) but high cost — possible misconfiguration"
        elif spike_percentage > 100:
            root_cause = f"Cost doubled — possible accidental resource duplication or runaway process"
        else:
            root_cause = f"Unusual spike on {day_of_week} — {spike_percentage:.1f}% above 30-day average"

        # Check if anomaly already exists
        existing = db.query(Anomaly).filter(
            Anomaly.service_id == service_id,
            Anomaly.date == latest_cost.date
        ).first()

        if not existing:
            anomaly = Anomaly(
                service_id=service_id,
                date=latest_cost.date,
                expected_amount=round(average, 2),
                actual_amount=latest_cost.amount,
                spike_percentage=round(spike_percentage, 2),
                root_cause=root_cause,
                severity=severity
            )
            db.add(anomaly)
            db.commit()
            db.refresh(anomaly)
            anomalies_found.append(anomaly)

    return anomalies_found