# ⚡ QUICK REFERENCE CARD

## 🚀 Start Application (Copy & Paste)

### Terminal 1 - Backend:
```powershell
cd "d:\AI Database Query\backend"
.\venv\Scripts\Activate.ps1
python main.py
```

### Terminal 2 - Frontend:
```powershell
cd "d:\AI Database Query\frontend"
npm run dev
```

### Open Browser:
```
http://localhost:3000
```

---

## 📡 URLs

| Service | URL |
|---------|-----|
| 🎨 **Frontend** | http://localhost:3000 |
| 🔌 **Backend API** | http://localhost:8000 |
| 📖 **API Docs** | http://localhost:8000/docs |
| ✅ **Health Check** | http://localhost:8000/health |

---

## 🗂️ Key Files

### Backend:
- `backend/main.py` - FastAPI server
- `backend/app/api/routes/query.py` - Query endpoints
- `backend/.env` - Configuration

### Frontend:
- `frontend/src/App.tsx` - Main app
- `frontend/src/pages/QueryAnalysisPage.tsx` - Main page
- `frontend/src/services/api.ts` - API client

---

## 🐛 Quick Fixes

### Backend won't start:
```powershell
cd backend
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Frontend won't start:
```powershell
cd frontend
rm -r node_modules
npm install
```

### Database connection failed:
- Edit `backend/.env`
- Set correct `DB_PASSWORD`
- Restart backend

---

## 📝 Sample Query

```sql
SELECT u.name, COUNT(o.id) as orders
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
GROUP BY u.name
ORDER BY orders DESC
LIMIT 10;
```

---

## 🎯 Architecture

```
React Frontend (3000)
       ↓ REST API
FastAPI Backend (8000)
       ↓ SQL
PostgreSQL Database
```

---

## 📚 Documentation

- `README_FULLSTACK.md` - Complete guide
- `STARTUP_GUIDE.md` - Setup instructions
- `backend/README.md` - Backend details
- `frontend/README.md` - Frontend details
- `PROJECT_SUMMARY_FULLSTACK.md` - Summary

---

## ✅ Checklist

```
□ PostgreSQL running
□ Backend terminal open & running
□ Frontend terminal open & running
□ Browser at localhost:3000
□ No errors in terminals
```

---

## 🆘 Emergency Commands

**Kill processes:**
```powershell
# Backend (port 8000)
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Frontend (port 3000)
netstat -ano | findstr :3000
taskkill /PID <PID> /F
```

**Fresh start:**
```powershell
# Backend
cd backend
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py

# Frontend
cd frontend
npm install
npm run dev
```

---

## 🎓 Features

✅ Query Analysis with AI
✅ Execution Plan Visualization (D3.js)
✅ Anti-Pattern Detection
✅ Index Recommendations
✅ Query Rewrites
✅ Plan Comparison
✅ Learning Center
✅ Beginner/Advanced Mode

---

## 🛠️ Tech Stack

**Frontend:** React 18, TypeScript, Vite, TailwindCSS, D3.js, Monaco Editor

**Backend:** FastAPI, Python 3.9+, Pydantic, Uvicorn

**Database:** PostgreSQL 12+

---

## 🎯 First Steps

1. Start backend & frontend
2. Open http://localhost:3000
3. Paste a SQL query
4. Click "Analyze Query"
5. Explore results!

---

**Happy Optimizing! 🚀**
