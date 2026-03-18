from fastapi import FastAPI

from app.database import Base, engine
from app.routes import ai_agent, anomalies, costs, forecast, suggestions

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Cloud Cost Intelligence Engine",
    description="Predict, Detect and Optimize Cloud Costs - Next Generation FinOps API",
    version="1.0.0"
)

app.include_router(costs.router)
app.include_router(anomalies.router)
app.include_router(forecast.router)
app.include_router(suggestions.router)
app.include_router(ai_agent.router)

@app.get("/")
def root():
    return {
        "message": "Welcome to Cloud Cost Intelligence Engine",
        "features": [
            "Daily cost tracking per cloud service",
            "Automatic anomaly detection with root cause",
            "Next month cost forecasting",
            "Waste score per service",
            "Optimization suggestions with potential savings"
        ],
        "docs": "Visit /docs to explore all APIs"
    }    