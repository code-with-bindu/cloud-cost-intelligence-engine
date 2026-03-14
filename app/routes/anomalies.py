from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import Anomaly, Service
from app.schemas.schemas import AnomalyResponse

router = APIRouter(
    prefix="/anomalies",
    tags=["Anomalies"]
)

# Get all anomalies
@router.get("/", response_model=List[AnomalyResponse])
def get_all_anomalies(db: Session = Depends(get_db)):
    anomalies = db.query(Anomaly).order_by(Anomaly.created_at.desc()).all()
    return anomalies


# Get anomalies by service
@router.get("/service/{service_id}", response_model=List[AnomalyResponse])
def get_service_anomalies(service_id: int, db: Session = Depends(get_db)):
    service = db.query(Service).filter(Service.id == service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")
    anomalies = db.query(Anomaly).filter(
        Anomaly.service_id == service_id
    ).order_by(Anomaly.created_at.desc()).all()
    return anomalies


# Get anomalies by severity
@router.get("/severity/{severity}", response_model=List[AnomalyResponse])
def get_anomalies_by_severity(severity: str, db: Session = Depends(get_db)):
    valid = ["MEDIUM", "HIGH", "CRITICAL"]
    if severity.upper() not in valid:
        raise HTTPException(status_code=400, detail=f"Severity must be one of {valid}")
    anomalies = db.query(Anomaly).filter(
        Anomaly.severity == severity.upper()
    ).all()
    return anomalies


# Get anomaly summary
@router.get("/summary")
def get_anomaly_summary(db: Session = Depends(get_db)):
    total = db.query(Anomaly).count()
    critical = db.query(Anomaly).filter(Anomaly.severity == "CRITICAL").count()
    high = db.query(Anomaly).filter(Anomaly.severity == "HIGH").count()
    medium = db.query(Anomaly).filter(Anomaly.severity == "MEDIUM").count()

    return {
        "total_anomalies": total,
        "critical": critical,
        "high": high,
        "medium": medium,
        "message": "Immediate action required!" if critical > 0 else "System looks stable"
    }