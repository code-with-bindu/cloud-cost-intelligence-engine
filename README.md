# Cloud Cost Intelligence Engine 🧠☁️

A next-generation FinOps REST API built with **FastAPI** and **PostgreSQL** that goes beyond simple cost tracking — it **predicts**, **detects anomalies**, and **suggests optimizations** automatically.

> "Not just track cloud costs — PREDICT them, EXPLAIN them, and SUGGEST fixes automatically."

## Features

- **Daily Cost Tracking** — Track spending per cloud service (EC2, S3, Kubernetes etc)
- **Automatic Anomaly Detection** — Detects spending spikes with root cause analysis and severity levels (MEDIUM/HIGH/CRITICAL)
- **Cost Forecasting** — Predicts next month's bill based on current spending trends
- **Waste Score** — Scores each service 0-100 based on usage efficiency
- **Optimization Suggestions** — Auto-generates money-saving suggestions with potential savings amount
- **Company-wide Reports** — Full spending summary across all cloud services

## 🛠️ Tech Stack

- **FastAPI** — REST API framework
- **PostgreSQL** — Relational database
- **SQLAlchemy** — ORM with indexed tables for performance
- **Pydantic** — Data validation
- **Uvicorn** — ASGI server
- **Python** — Core business logic for anomaly detection and forecasting

## Installation
```bash
# Clone the repo
git clone https://github.com/code-with-bindu/cloud-cost-intelligence-engine

# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install fastapi uvicorn sqlalchemy psycopg2-binary pydantic python-dotenv

# Run the server
uvicorn main:app --reload
```

## API Endpoints

### Costs
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /costs/services | Add a cloud service |
| GET | /costs/services | Get all services |
| POST | /costs/upload | Upload daily cost data |
| GET | /costs/summary | Cost summary for all services |

### Anomalies
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /anomalies/ | Get all detected anomalies |
| GET | /anomalies/severity/{severity} | Filter by MEDIUM/HIGH/CRITICAL |
| GET | /anomalies/summary | Anomaly summary report |

### Forecast
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /forecast/{service_id} | Forecast for specific service |
| GET | /forecast/company/total | Company-wide forecast |

### Suggestions
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /suggestions/generate/{service_id} | Generate optimization suggestions |
| GET | /suggestions/waste-score/{service_id} | Get waste score for service |
| GET | /suggestions/waste-score/all/report | Waste report for all services |

## 🌐 API Docs
```
http://127.0.0.1:8000/docs
```

## 💡 How It Works

1. Upload daily cost data for each cloud service
2. System automatically detects anomalies after every upload
3. Get next month cost predictions based on trends
4. Generate waste scores and optimization suggestions
5. View company-wide spending reports