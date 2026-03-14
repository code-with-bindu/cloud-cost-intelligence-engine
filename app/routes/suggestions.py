from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import Service, Suggestion
from app.schemas.schemas import SuggestionResponse, WasteScoreResponse
from app.services.suggestion_engine import (calculate_waste_score,
                                            generate_suggestions)

router = APIRouter(
    prefix="/suggestions",
    tags=["Suggestions"]
)

# Generate suggestions for a service
@router.post("/generate/{service_id}", response_model=List[SuggestionResponse])
def generate_service_suggestions(service_id: int, db: Session = Depends(get_db)):
    service = db.query(Service).filter(Service.id == service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")

    suggestions = generate_suggestions(service_id, db)
    if not suggestions:
        raise HTTPException(status_code=400, detail="Not enough data to generate suggestions")
    return suggestions


# Get all suggestions
@router.get("/", response_model=List[SuggestionResponse])
def get_all_suggestions(db: Session = Depends(get_db)):
    return db.query(Suggestion).order_by(Suggestion.priority).all()


# Get suggestions by priority
@router.get("/priority/{priority}", response_model=List[SuggestionResponse])
def get_suggestions_by_priority(priority: str, db: Session = Depends(get_db)):
    valid = ["HIGH", "MEDIUM", "LOW"]
    if priority.upper() not in valid:
        raise HTTPException(status_code=400, detail=f"Priority must be one of {valid}")
    return db.query(Suggestion).filter(
        Suggestion.priority == priority.upper()
    ).all()


# Get waste score for a service
@router.get("/waste-score/{service_id}", response_model=WasteScoreResponse)
def get_waste_score(service_id: int, db: Session = Depends(get_db)):
    service = db.query(Service).filter(Service.id == service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")

    score = calculate_waste_score(service_id, db)
    if not score:
        raise HTTPException(status_code=400, detail="Not enough data to calculate waste score")
    return score


# Get waste scores for all services
@router.get("/waste-score/all/report")
def get_all_waste_scores(db: Session = Depends(get_db)):
    services = db.query(Service).all()
    scores = []
    for service in services:
        score = calculate_waste_score(service.id, db)
        if score:
            scores.append(score)

    scores.sort(key=lambda x: x["waste_score"], reverse=True)

    total_potential_savings = sum(s["potential_savings"] for s in scores)

    return {
        "waste_scores": scores,
        "total_potential_savings": round(total_potential_savings, 2),
        "most_wasteful_service": scores[0]["service_name"] if scores else None,
        "alert": f"You could save ${total_potential_savings:.2f} by optimizing wasteful services!" if total_potential_savings > 0 else "All services look optimized!"
    }