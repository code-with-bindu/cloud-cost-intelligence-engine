# Cloud Cost Intelligence Engine 🧠☁️

A next-generation FinOps REST API built with **FastAPI** and **PostgreSQL** that goes beyond simple cost tracking — it **predicts**, **detects anomalies**, **suggests optimizations**, and answers questions in **plain English using AI**.

> "Not just track cloud costs — PREDICT them, EXPLAIN them, and SUGGEST fixes automatically."

## 🚀 Features

- **Daily Cost Tracking** — Track spending per cloud service (EC2, S3, Kubernetes etc)
- **Automatic Anomaly Detection** — Detects spending spikes with root cause analysis and severity levels (MEDIUM/HIGH/CRITICAL)
- **Cost Forecasting** — Predicts next month's bill based on 60-day spending trends
- **Waste Score** — Scores each service 0-100 based on usage efficiency
- **Optimization Suggestions** — Auto-generates money-saving suggestions with exact savings amount
- **AI Agent** — Ask cloud cost questions in plain English, get instant actionable answers powered by Groq LLM
- **Company-wide Reports** — Full spending summary across all cloud services

## 🛠️ Tech Stack

- **FastAPI** — REST API framework
- **PostgreSQL** — Relational database
- **SQLAlchemy** — ORM with indexed tables for performance
- **Pydantic** — Data validation
- **Uvicorn** — ASGI server
- **Groq LLM** — AI Agent for natural language cost analysis
- **Python** — Core business logic for anomaly detection and forecasting

## 📦 Installation
```bash
# Clone the repo
git clone https://github.com/code-with-bindu/cloud-cost-intelligence-engine

# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install fastapi uvicorn sqlalchemy psycopg2-binary pydantic python-dotenv groq

# Add your Groq API key to .env file
GROQ_API_KEY=your_key_here
DATABASE_URL=postgresql://postgres:password@localhost:5432/cloud_cost_intelligence

# Run the server
uvicorn main:app --reload
```

## 📡 API Endpoints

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

### 🤖 AI Agent
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /agent/analyze | Ask any cloud cost question in plain English |

## 🤖 AI Agent Example
```json
Request:
{
  "question": "What is wrong with my cloud costs and how can I save money?"
}

Response:
{
  "question": "What is wrong with my cloud costs?",
  "answer": "Your EC2 service spiked 196% due to low usage hours — possible misconfiguration. Switch to on-demand to save $136/month.",
  "data_analyzed": {
    "services_count": 3,
    "anomalies_count": 1,
    "suggestions_count": 1
  }
}
```

## 🌐 API Docs
```
http://127.0.0.1:8000/docs
```

## 💡 How It Works

1. Upload daily cost data for each cloud service
2. System automatically detects anomalies after every upload
3. Get next month cost predictions based on trends
4. Generate waste scores and optimization suggestions
5. Ask AI Agent questions in plain English — get instant answers
6. View company-wide spending reports