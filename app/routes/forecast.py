from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import Service
from app.schemas.schemas import ForecastResponse
from app.services.forecast_engine import calculate_forecast

router = APIRouter(
    prefix="/forecast",
    tags=["Forecast"]
)

# Get forecast for a specific service
@router.get("/{service_id}", response_model=ForecastResponse)
def get_service_forecast(service_id: int, db: Session = Depends(get_db)):
    service = db.query(Service).filter(Service.id == service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")

    forecast = calculate_forecast(service_id, db)
    if not forecast:
        raise HTTPException(status_code=400, detail="Not enough data to forecast. Upload at least 7 days of costs.")

    return forecast


# Get forecast for all services
@router.get("/", response_model=List[ForecastResponse])
def get_all_forecasts(db: Session = Depends(get_db)):
    services = db.query(Service).all()
    forecasts = []
    for service in services:
        forecast = calculate_forecast(service.id, db)
        if forecast:
            forecasts.append(forecast)
    return forecasts


# Get total company forecast
@router.get("/company/total")
def get_company_forecast(db: Session = Depends(get_db)):
    services = db.query(Service).all()
    total_current = 0
    total_predicted = 0
    increasing_services = []

    for service in services:
        forecast = calculate_forecast(service.id, db)
        if forecast:
            total_current += forecast["current_month_spent"]
            total_predicted += forecast["predicted_next_month"]
            if forecast["trend"] == "INCREASING":
                increasing_services.append(forecast["service_name"])

    percentage_change = 0
    if total_current > 0:
        percentage_change = ((total_predicted - total_current) / total_current) * 100

    return {
        "current_month_total": round(total_current, 2),
        "predicted_next_month_total": round(total_predicted, 2),
        "percentage_change": round(percentage_change, 2),
        "increasing_services": increasing_services,
        "alert": f"Warning! {len(increasing_services)} services are trending up!" if increasing_services else "Company spend looks stable"
    }