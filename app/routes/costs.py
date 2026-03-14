from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import DailyCost, Service
from app.schemas.schemas import (DailyCostCreate, DailyCostResponse,
                                 ServiceCreate, ServiceResponse)
from app.services.anomaly_engine import detect_anomalies

router = APIRouter(
    prefix="/costs",
    tags=["Costs"]
)

# Create a service
@router.post("/services", response_model=ServiceResponse)
def create_service(service: ServiceCreate, db: Session = Depends(get_db)):
    existing = db.query(Service).filter(Service.name == service.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Service already exists")
    
    new_service = Service(
        name=service.name,
        provider=service.provider,
        description=service.description
    )
    db.add(new_service)
    db.commit()
    db.refresh(new_service)
    return new_service


# Get all services
@router.get("/services", response_model=List[ServiceResponse])
def get_all_services(db: Session = Depends(get_db)):
    return db.query(Service).all()


# Upload daily cost
@router.post("/upload", response_model=DailyCostResponse)
def upload_daily_cost(cost: DailyCostCreate, db: Session = Depends(get_db)):
    service = db.query(Service).filter(Service.id == cost.service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")

    new_cost = DailyCost(
        service_id=cost.service_id,
        date=cost.date,
        amount=cost.amount,
        usage_hours=cost.usage_hours
    )
    db.add(new_cost)
    db.commit()
    db.refresh(new_cost)

    # Auto detect anomalies after every upload
    detect_anomalies(cost.service_id, db)

    return new_cost


# Get all costs for a service
@router.get("/service/{service_id}", response_model=List[DailyCostResponse])
def get_service_costs(service_id: int, db: Session = Depends(get_db)):
    service = db.query(Service).filter(Service.id == service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")
    return db.query(DailyCost).filter(DailyCost.service_id == service_id).all()


# Get cost summary for all services
@router.get("/summary")
def get_cost_summary(db: Session = Depends(get_db)):
    services = db.query(Service).all()
    summary = []
    for service in services:
        costs = db.query(DailyCost).filter(DailyCost.service_id == service.id).all()
        total = sum(c.amount for c in costs)
        summary.append({
            "service_name": service.name,
            "provider": service.provider,
            "total_spent": round(total, 2),
            "days_tracked": len(costs)
        })
    return summary