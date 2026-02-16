# AI Database Query Optimizer - React + FastAPI Edition

## 🎉 Complete Full-Stack Architecture

A production-quality AI-powered database query optimizer with **decoupled frontend-backend architecture**.

### 🏗️ Architecture

```
┌─────────────────────────────────────────────┐
│         React + TypeScript Frontend          │
│     (Vite, TailwindCSS, D3.js, Monaco)      │
└──────────────────┬──────────────────────────┘
                   │ REST API
                   │ (JSON)
┌──────────────────▼──────────────────────────┐
│           FastAPI Backend                    │
│    (Python, PostgreSQL, OpenAI)             │
└──────────────────┬──────────────────────────┘
                   │
┌──────────────────▼──────────────────────────┐
│         PostgreSQL Database                  │
│    (EXPLAIN / EXPLAIN ANALYZE)              │
└──────────────────────────────────────────────┘
```

### ✨ Key Features

✅ **Frontend (React + TypeScript)**
- Monaco Editor for SQL syntax highlighting
- D3.js for interactive execution plan visualization
- Responsive UI with TailwindCSS
- Real-time API integration with Axios
- Type-safe with TypeScript

✅ **Backend (FastAPI + Python)**
- RESTful API design
- Async request handling
- Pydantic schema validation
- CORS enabled for cross-origin requests
- Comprehensive error handling

✅ **Core Functionality**
- AI-powered query explanations
- 8+ anti-pattern detectors
- Smart index recommendations
- Query rewrite suggestions
- Side-by-side plan comparison
- Interactive learning center

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.9+**
- **Node.js 18+** and npm
- **PostgreSQL 12+**
- Git

### 1️⃣ Backend Setup

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your database credentials

# Run FastAPI server
python main.py
```

Backend will start at: **http://localhost:8000**
API docs available at: **http://localhost:8000/docs**

### 2️⃣ Frontend Setup

```bash
# Navigate to frontend (in a new terminal)
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend will start at: **http://localhost:3000**

### 3️⃣ Database Setup

```bash
# Create test database
createdb testdb

# Load sample data
psql -d testdb -f data/test_database.sql
```

---

## 📁 Project Structure

```
AI Database Query/
│
├── backend/                    # FastAPI Backend
│   ├── app/
│   │   ├── api/
│   │   │   ├── routes/        # API endpoints
│   │   │   │   ├── query.py   # Query analysis
│   │   │   │   ├── comparison.py  # Plan comparison
│   │   │   │   ├── learning.py    # Learning center
│   │   │   │   └── health.py      # Health checks
│   │   │   └── router.py      # Main router
│   │   ├── core/
│   │   │   └── config.py      # Configuration
│   │   └── schemas/
│   │       └── __init__.py    # Pydantic models
│   ├── main.py                # FastAPI app
│   ├── requirements.txt       # Python dependencies
│   └── .env.example           # Environment template
│
├── frontend/                   # React Frontend
│   ├── src/
│   │   ├── components/        # UI components
│   │   │   ├── Layout.tsx
│   │   │   ├── SQLEditor.tsx
│   │   │   └── ExecutionPlanVisualizer.tsx
│   │   ├── pages/             # Page components
│   │   │   ├── QueryAnalysisPage.tsx
│   │   │   ├── ComparisonPage.tsx
│   │   │   └── LearningPage.tsx
│   │   ├── services/
│   │   │   └── api.ts         # API client
│   │   ├── types/
│   │   │   └── index.ts       # TypeScript types
│   │   ├── context/
│   │   │   └── AppContext.tsx # Global state
│   │   ├── lib/
│   │   │   └── utils.ts       # Utility functions
│   │   ├── App.tsx            # Main app
│   │   ├── main.tsx           # Entry point
│   │   └── index.css          # Global styles
│   ├── package.json           # Node dependencies
│   ├── vite.config.ts         # Vite config
│   ├── tailwind.config.js     # Tailwind config
│   └── tsconfig.json          # TypeScript config
│
├── src/                        # Shared Python services
│   ├── services/              # Business logic
│   ├── models/                # Data models
│   ├── data_access/           # DB & cache
│   └── utils/                 # Utilities
│
├── data/                       # Sample data
│   ├── test_database.sql      # Test schema
│   └── sample_queries.sql     # Example queries
│
└── README_FULLSTACK.md        # This file
```

---

## 🔌 API Endpoints

### Health Check
- `GET /health` - API health status

### Query Analysis
- `POST /api/v1/query/analyze` - Analyze SQL query
- `GET /api/v1/query/validate` - Validate query syntax

### Plan Comparison
- `POST /api/v1/comparison/compare` - Compare two execution plans

### Learning Center
- `GET /api/v1/learning/concepts` - Get all concepts
- `GET /api/v1/learning/concept/{name}` - Get concept details
- `GET /api/v1/learning/search` - Search concepts
- `GET /api/v1/learning/tips` - Get learning tips
- `GET /api/v1/learning/glossary` - Get full glossary

📘 **Interactive API Docs**: http://localhost:8000/docs

---

## 🎨 Frontend Features

### Query Analysis Page
- Monaco Editor with SQL syntax highlighting
- One-click query analysis
- AI-powered explanations (beginner/advanced modes)
- Interactive execution plan visualization with D3.js
- Anti-pattern detection with severity levels
- Index recommendations with DDL statements
- Query rewrite suggestions
- Copy/download functionality

### Comparison Page
- Side-by-side query comparison
- Performance metrics dashboard
- Cost and time improvements visualization
- Key improvements summary
- Visual plan diff

### Learning Center
- Searchable concept glossary
- Simple and detailed explanations
- Related concepts navigation
- Learning tips and best practices

---

## 🛠️ Development

### Backend Development

```bash
cd backend

# Run with auto-reload
python main.py

# Run with uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Run tests (if you add them)
pytest tests/ -v
```

### Frontend Development

```bash
cd frontend

# Development server with HMR
npm run dev

# Type checking
npm run type-check

# Linting
npm run lint

# Build for production
npm run build

# Preview production build
npm run preview
```

---

## 🚢 Production Deployment

### Backend (Docker)

Create `backend/Dockerfile`:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:
```bash
docker build -t query-optimizer-backend .
docker run -p 8000:8000 --env-file .env query-optimizer-backend
```

### Frontend (Vercel/Netlify)

```bash
cd frontend
npm run build
# Deploy dist/ folder
```

Or use Docker:
```dockerfile
FROM node:18-alpine as build
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

---

## 🔧 Configuration

### Backend (.env)
```env
# Database
DB_HOST=localhost
DB_PORT=5432
DB_NAME=testdb
DB_USER=postgres
DB_PASSWORD=your_password

# AI (Optional)
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...

# Server
PORT=8000
CORS_ORIGINS=http://localhost:3000
```

### Frontend (.env)
```env
VITE_API_URL=http://localhost:8000/api/v1
```

---

## 📊 Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | React 18 | UI framework |
| | TypeScript | Type safety |
| | Vite | Build tool |
| | TailwindCSS | Styling |
| | D3.js | Visualizations |
| | Monaco Editor | SQL editor |
| | Axios | HTTP client |
| | React Router | Routing |
| **Backend** | FastAPI | API framework |
| | Pydantic | Validation |
| | Uvicorn | ASGI server |
| | psycopg2 | PostgreSQL driver |
| | sqlparse | SQL parsing |
| **Database** | PostgreSQL 12+ | Primary database |
| **AI** | OpenAI API | LLM explanations |
| | Rule-based | Fallback logic |

---

## 🧪 Testing

```bash
# Backend tests (when added)
cd backend
pytest tests/ --cov=app

# Frontend tests (when added)
cd frontend
npm test
```

---

## 📝 API Examples

### Analyze Query

**Request:**
```bash
curl -X POST http://localhost:8000/api/v1/query/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "query": "SELECT * FROM users WHERE id = 1",
    "analyze": true,
    "beginner_mode": false
  }'
```

**Response:**
```json
{
  "query": "SELECT * FROM users WHERE id = 1",
  "is_valid": true,
  "complexity": "Simple",
  "tables": ["users"],
  "execution_plan": { ... },
  "ai_explanation": { ... },
  "optimization": { ... }
}
```

---

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

---

## 📄 License

This project is open-source and available under the MIT License.

---

## 🎓 Perfect For

✅ Final year projects
✅ Hackathons
✅ Technical interviews
✅ Portfolio projects
✅ Learning full-stack development
✅ Database optimization practice

---

## 🆘 Troubleshooting

### Backend Issues

**Cannot connect to database:**
```bash
# Check PostgreSQL is running
pg_isready

# Test connection
psql -h localhost -U postgres -d testdb
```

**Import errors:**
```bash
# Ensure proper Python path
export PYTHONPATH="${PYTHONPATH}:${PWD}"
```

### Frontend Issues

**Module not found:**
```bash
# Clear node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

**CORS errors:**
- Ensure backend CORS_ORIGINS includes frontend URL
- Check backend is running on correct port

---

## 🎯 Next Steps

1. ✅ Backend and frontend are running
2. ✅ Database is set up with sample data
3. 📝 Open http://localhost:3000
4. 🎨 Try analyzing a query
5. 🔍 Explore the comparison feature
6. 📚 Browse the learning center

---

## 📮 Support

- **Issues**: Open a GitHub issue
- **Questions**: Check the `/docs` API documentation
- **Improvements**: Submit a Pull Request

---

**Built with ❤️ using React, FastAPI, and PostgreSQL**
