import os

from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException
from groq import Groq
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import Anomaly, DailyCost, Service, Suggestion

load_dotenv()

router = APIRouter(
    prefix="/agent",
    tags=["AI Agent"]
)

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

class AgentQuery(BaseModel):
    question: str

@router.post("/analyze")
def analyze_costs(query: AgentQuery, db: Session = Depends(get_db)):
    # Gather all data from database
    services = db.query(Service).all()
    anomalies = db.query(Anomaly).order_by(Anomaly.created_at.desc()).limit(10).all()
    suggestions = db.query(Suggestion).order_by(Suggestion.created_at.desc()).limit(10).all()

    # Build context from your existing data
    services_data = [f"{s.name} ({s.provider})" for s in services]
    
    anomalies_data = [
        f"Service: {db.query(Service).filter(Service.id == a.service_id).first().name}, "
        f"Spike: {a.spike_percentage}%, Severity: {a.severity}, "
        f"Root Cause: {a.root_cause}"
        for a in anomalies
    ]

    suggestions_data = [
        f"Service: {db.query(Service).filter(Service.id == s.service_id).first().name}, "
        f"Suggestion: {s.suggestion_text}, "
        f"Potential Savings: ${s.potential_savings}, Priority: {s.priority}"
        for s in suggestions
    ]

    # Build prompt
    context = f"""
You are a Cloud FinOps AI Assistant. Analyze the following cloud cost data and answer the user's question.

Cloud Services: {', '.join(services_data)}

Recent Anomalies:
{chr(10).join(anomalies_data) if anomalies_data else 'No anomalies detected'}

Optimization Suggestions:
{chr(10).join(suggestions_data) if suggestions_data else 'No suggestions available'}

User Question: {query.question}

Give a clear, concise, actionable answer based on the data above.
"""

    # Call Groq AI
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": "You are a Cloud FinOps expert. Give clear, practical cost optimization advice based on real data."
            },
            {
                "role": "user",
                "content": context
            }
        ],
        max_tokens=500
    )

    answer = response.choices[0].message.content

    return {
        "question": query.question,
        "answer": answer,
        "data_analyzed": {
            "services_count": len(services),
            "anomalies_count": len(anomalies),
            "suggestions_count": len(suggestions)
        }
    }     

@router.get("/report")
def generate_report(db: Session = Depends(get_db)):
    # Gather all data
    services = db.query(Service).all()
    anomalies = db.query(Anomaly).all()
    suggestions = db.query(Suggestion).all()
    costs = db.query(DailyCost).all()

    total_spent = sum(c.amount for c in costs)
    total_savings = sum(s.potential_savings for s in suggestions)
    critical_count = len([a for a in anomalies if a.severity == "CRITICAL"])
    high_count = len([a for a in anomalies if a.severity == "HIGH"])

    context = f"""
You are a Cloud FinOps AI Assistant. Generate a professional cloud cost report based on this data:

Total Services Monitored: {len(services)}
Services: {', '.join([f"{s.name} ({s.provider})" for s in services])}

Total Cloud Spend: ${total_spent:.2f}
Total Anomalies Detected: {len(anomalies)}
Critical Anomalies: {critical_count}
High Anomalies: {high_count}

Anomaly Details:
{chr(10).join([f"- {db.query(Service).filter(Service.id == a.service_id).first().name}: {a.spike_percentage}% spike, {a.severity} severity, Root cause: {a.root_cause}" for a in anomalies])}

Optimization Opportunities:
{chr(10).join([f"- {db.query(Service).filter(Service.id == s.service_id).first().name}: {s.suggestion_text} (Save ${s.potential_savings})" for s in suggestions])}

Total Potential Savings: ${total_savings:.2f}

Generate a professional executive summary report with:
1. Overall cloud health status
2. Key findings
3. Critical issues
4. Top recommendations
5. Estimated savings
Keep it concise and actionable.
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": "You are a senior Cloud FinOps consultant. Generate clear, professional cost reports."
            },
            {
                "role": "user",
                "content": context
            }
        ],
        max_tokens=800
    )

    return {
        "report_type": "Executive Cloud Cost Report",
        "total_spent": round(total_spent, 2),
        "total_potential_savings": round(total_savings, 2),
        "anomalies_found": len(anomalies),
        "report": response.choices[0].message.content
    }


@router.get("/alert")
def check_critical_alerts(db: Session = Depends(get_db)):
    # Check for critical anomalies
    critical_anomalies = db.query(Anomaly).filter(
        Anomaly.severity == "CRITICAL"
    ).all()

    high_anomalies = db.query(Anomaly).filter(
        Anomaly.severity == "HIGH"
    ).all()

    if not critical_anomalies and not high_anomalies:
        return {
            "alert_level": "SAFE",
            "message": "No critical issues detected. Cloud costs look normal!",
            "anomalies_count": 0
        }

    alert_data = []
    for a in critical_anomalies + high_anomalies:
        service = db.query(Service).filter(Service.id == a.service_id).first()
        alert_data.append(
            f"{service.name}: {a.spike_percentage}% spike, "
            f"Expected ${a.expected_amount} but got ${a.actual_amount}, "
            f"Root cause: {a.root_cause}"
        )

    context = f"""
You are a Cloud FinOps AI Alert System. 
These critical cloud cost anomalies need immediate attention:

{chr(10).join(alert_data)}

Generate a urgent but clear alert message that:
1. States the severity
2. Explains what happened
3. Tells exactly what to do RIGHT NOW
Keep it short, urgent and actionable.
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": "You are a Cloud cost alert system. Generate urgent, clear alerts for critical cost anomalies."
            },
            {
                "role": "user",
                "content": context
            }
        ],
        max_tokens=400
    )

    return {
        "alert_level": "CRITICAL" if critical_anomalies else "HIGH",
        "critical_count": len(critical_anomalies),
        "high_count": len(high_anomalies),
        "alert_message": response.choices[0].message.content
    }
   