from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.models.models import DailyCost, Service, Suggestion


def generate_suggestions(service_id: int, db: Session):
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    
    costs = db.query(DailyCost).filter(
        DailyCost.service_id == service_id,
        DailyCost.date >= thirty_days_ago
    ).all()

    if not costs:
        return []

    service = db.query(Service).filter(Service.id == service_id).first()
    suggestions = []
    total_spent = sum(c.amount for c in costs)
    avg_usage_hours = sum(c.usage_hours for c in costs) / len(costs)
    avg_daily_cost = total_spent / len(costs)

    # Suggestion 1 — Low usage but high cost
    if avg_usage_hours < 12 and avg_daily_cost > 50:
        potential_savings = total_spent * 0.4
        suggestion = Suggestion(
            service_id=service_id,
            suggestion_text=f"{service.name} is running {avg_usage_hours:.1f} hrs/day on average but costing ${avg_daily_cost:.2f}/day. Consider switching to on-demand or serverless to save up to 40%.",
            potential_savings=round(potential_savings, 2),
            priority="HIGH"
        )
        db.add(suggestion)
        suggestions.append(suggestion)

    # Suggestion 2 — Consistently high cost
    elif avg_daily_cost > 200:
        potential_savings = total_spent * 0.25
        suggestion = Suggestion(
            service_id=service_id,
            suggestion_text=f"{service.name} is averaging ${avg_daily_cost:.2f}/day. Consider reserved instances or committed use discounts to save up to 25%.",
            potential_savings=round(potential_savings, 2),
            priority="HIGH"
        )
        db.add(suggestion)
        suggestions.append(suggestion)

    # Suggestion 3 — Medium cost with low usage
    elif avg_usage_hours < 18 and avg_daily_cost > 20:
        potential_savings = total_spent * 0.2
        suggestion = Suggestion(
            service_id=service_id,
            suggestion_text=f"{service.name} usage is only {avg_usage_hours:.1f} hrs/day. Schedule auto-shutdown during off-hours to save up to 20%.",
            potential_savings=round(potential_savings, 2),
            priority="MEDIUM"
        )
        db.add(suggestion)
        suggestions.append(suggestion)

    # Suggestion 4 — Stable low cost
    else:
        potential_savings = total_spent * 0.1
        suggestion = Suggestion(
            service_id=service_id,
            suggestion_text=f"{service.name} looks optimized. Monitor usage trends and consider rightsizing if workload decreases.",
            potential_savings=round(potential_savings, 2),
            priority="LOW"
        )
        db.add(suggestion)
        suggestions.append(suggestion)

    db.commit()
    return suggestions


def calculate_waste_score(service_id: int, db: Session):
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    costs = db.query(DailyCost).filter(
        DailyCost.service_id == service_id,
        DailyCost.date >= thirty_days_ago
    ).all()

    if not costs:
        return None

    service = db.query(Service).filter(Service.id == service_id).first()
    avg_usage_hours = sum(c.usage_hours for c in costs) / len(costs)
    total_spent = sum(c.amount for c in costs)
    avg_daily_cost = total_spent / len(costs)

    # Calculate waste score 0-100
    waste_score = 0

    # Low usage hours = high waste
    if avg_usage_hours < 8:
        waste_score += 50
    elif avg_usage_hours < 12:
        waste_score += 35
    elif avg_usage_hours < 18:
        waste_score += 20
    else:
        waste_score += 5

    # High cost with low usage = more waste
    if avg_daily_cost > 100 and avg_usage_hours < 12:
        waste_score += 30
    elif avg_daily_cost > 50 and avg_usage_hours < 18:
        waste_score += 20
    else:
        waste_score += 5

    # Determine reason
    if waste_score >= 70:
        reason = f"Very low usage ({avg_usage_hours:.1f} hrs/day) with high cost (${avg_daily_cost:.2f}/day) — significant waste detected"
    elif waste_score >= 40:
        reason = f"Moderate usage ({avg_usage_hours:.1f} hrs/day) — room for optimization"
    else:
        reason = f"Good utilization ({avg_usage_hours:.1f} hrs/day) — minimal waste detected"

    potential_savings = total_spent * (waste_score / 100) * 0.5

    return {
        "service_name": service.name,
        "provider": service.provider,
        "waste_score": min(waste_score, 100),
        "reason": reason,
        "potential_savings": round(potential_savings, 2)
    }