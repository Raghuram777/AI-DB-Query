# Backend - FastAPI Server

## Quick Start

### 1. Install Dependencies

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy example env file
copy .env.example .env

# Edit .env with your settings
# Required: DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD
# Optional: OPENAI_API_KEY for AI explanations
```

### 3. Run Server

```bash
python main.py
```

Server will start at: http://localhost:8000

API Documentation: http://localhost:8000/docs

## API Endpoints

### Core Endpoints

- `GET /` - Welcome message
- `GET /health` - Health check
- `POST /api/v1/query/analyze` - Analyze SQL query
- `POST /api/v1/comparison/compare` - Compare execution plans
- `GET /api/v1/learning/concepts` - Get learning concepts

### Testing

```bash
# Test health endpoint
curl http://localhost:8000/health

# Test query analysis
curl -X POST http://localhost:8000/api/v1/query/analyze \
  -H "Content-Type: application/json" \
  -d '{"query": "SELECT * FROM users LIMIT 10", "analyze": true}'
```

## Project Structure

```
backend/
├── app/
│   ├── api/
│   │   ├── routes/          # API route handlers
│   │   └── router.py        # Main API router
│   ├── core/
│   │   └── config.py        # Configuration
│   └── schemas/
│       └── __init__.py      # Pydantic schemas
├── main.py                  # FastAPI application
├── requirements.txt         # Python dependencies
└── .env.example            # Environment template
```

## Configuration

Edit `.env`:

```env
# Database Configuration
DB_HOST=localhost
DB_PORT=5432
DB_NAME=testdb
DB_USER=postgres
DB_PASSWORD=your_password

# AI Configuration (Optional)
OPENAI_API_KEY=sk-your-key-here

# Server Configuration
PORT=8000
HOST=0.0.0.0
RELOAD=true
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# Logging
LOG_LEVEL=INFO
```

## Development

```bash
# Run with auto-reload
python main.py

# Or with uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Check logs
tail -f logs/app.log
```

## Dependencies

All services from the existing `src/` directory are reused:

- Query Parser
- Plan Extractor
- Anti-Pattern Detector
- Optimizer
- AI Explainer
- Visualization (data preparation)
- Comparison
- Learning

The backend acts as a REST API wrapper around these services.

## CORS

Frontend origins are configured in `.env`:

```env
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

Add production URLs when deploying.
