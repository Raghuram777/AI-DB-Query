# 🚀 STARTUP GUIDE - React + FastAPI Full-Stack

## ✅ Prerequisites Checklist

Before starting, ensure you have:

- [ ] Python 3.9+ installed (`python --version`)
- [ ] Node.js 18+ installed (`node --version`)
- [ ] PostgreSQL 12+ running (`pg_isready`)
- [ ] Git installed

---

## 📦 Complete Setup (One-Time)

### Step 1: Database Setup

```powershell
# Create database
createdb testdb

# Load sample data
cd "d:\AI Database Query"
psql -d testdb -f data\test_database.sql

# Verify
psql -d testdb -c "SELECT COUNT(*) FROM users;"
# Should return 1000 users
```

### Step 2: Backend Setup

```powershell
# Navigate to backend
cd "d:\AI Database Query\backend"

# Create virtual environment
python -m venv venv

# Activate (Windows PowerShell)
.\venv\Scripts\Activate.ps1

# If execution policy error:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Install dependencies
pip install -r requirements.txt

# Configure environment
copy .env.example .env
# Edit .env with your database password
notepad .env
```

**Edit .env:**
```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=testdb
DB_USER=postgres
DB_PASSWORD=YOUR_PASSWORD_HERE
```

### Step 3: Frontend Setup

```powershell
# Open NEW PowerShell window
cd "d:\AI Database Query\frontend"

# Install dependencies
npm install

# This will take 2-3 minutes
```

---

## 🎬 Running the Application

### Option 1: Manual (Recommended for Development)

**Terminal 1 - Backend:**
```powershell
cd "d:\AI Database Query\backend"
.\venv\Scripts\Activate.ps1
python main.py
```

Wait for: `INFO: Uvicorn running on http://0.0.0.0:8000`

**Terminal 2 - Frontend:**
```powershell
cd "d:\AI Database Query\frontend"
npm run dev
```

Wait for: `Local: http://localhost:3000/`

### Option 2: Quick Start Script

Create `start.ps1` in project root:

```powershell
# Start Backend
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd backend; .\venv\Scripts\Activate.ps1; python main.py"

# Wait for backend to start
Start-Sleep -Seconds 3

# Start Frontend
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd frontend; npm run dev"

Write-Host "✅ Backend: http://localhost:8000" -ForegroundColor Green
Write-Host "✅ Frontend: http://localhost:3000" -ForegroundColor Green
Write-Host "✅ API Docs: http://localhost:8000/docs" -ForegroundColor Green
```

Run: `.\start.ps1`

---

## 🎯 First Use

1. Open browser: http://localhost:3000
2. You should see the Query Analyzer interface
3. Try the sample query or paste your own:

```sql
SELECT u.id, u.name, COUNT(o.id) as order_count
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
WHERE u.created_at > '2023-01-01'
GROUP BY u.id, u.name
HAVING COUNT(o.id) > 5
ORDER BY order_count DESC;
```

4. Click "Analyze Query" and wait for results!

---

## 🔍 Verify Everything Works

### Test Backend

```powershell
# Health check
curl http://localhost:8000/health

# Expected: {"status":"healthy","version":"1.0.0"}
```

### Test Frontend

1. Open http://localhost:3000
2. Should see navigation with 3 tabs
3. SQL editor should load
4. No console errors (F12 DevTools)

### Test Database Connection

```powershell
psql -d testdb -c "SELECT COUNT(*) FROM users;"
# Should return 1000
```

---

## 🐛 Troubleshooting

### Backend Issues

**Error: ModuleNotFoundError**
```powershell
# Ensure virtual environment is activated
cd backend
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Error: Cannot connect to database**
```powershell
# Check PostgreSQL is running
pg_isready

# Test connection manually
psql -h localhost -U postgres -d testdb

# Check credentials in backend/.env
```

**Error: Port 8000 already in use**
```powershell
# Find and kill process
netstat -ano | findstr :8000
taskkill /PID <PID_NUMBER> /F

# Or change port in backend/.env
PORT=8001
```

### Frontend Issues

**Error: Cannot find module**
```powershell
cd frontend
rm -r node_modules
rm package-lock.json
npm install
```

**Error: CORS policy**
- Backend must be running first
- Check backend/.env has: `CORS_ORIGINS=http://localhost:3000`
- Restart backend after changing CORS settings

**Error: Port 3000 already in use**
```powershell
# Vite will auto-increment to 3001
# Or kill process on port 3000
netstat -ano | findstr :3000
taskkill /PID <PID_NUMBER> /F
```

### Database Issues

**Error: database "testdb" does not exist**
```powershell
createdb testdb
psql -d testdb -f data\test_database.sql
```

**Error: relation "users" does not exist**
```powershell
# Reload sample data
psql -d testdb -f data\test_database.sql
```

---

## 📊 URLs Reference

| Service | URL | Purpose |
|---------|-----|---------|
| **Frontend** | http://localhost:3000 | Main UI |
| **Backend API** | http://localhost:8000 | REST API |
| **API Docs** | http://localhost:8000/docs | Swagger UI |
| **API Redoc** | http://localhost:8000/redoc | Alternative docs |
| **Health Check** | http://localhost:8000/health | Status check |

---

## 🔧 Development Workflow

1. **Make Backend Changes:**
   - Edit files in `backend/app/`
   - Server auto-reloads (FastAPI has `--reload`)
   - Test at http://localhost:8000/docs

2. **Make Frontend Changes:**
   - Edit files in `frontend/src/`
   - Vite HMR updates instantly
   - Check browser console for errors

3. **Test API Integration:**
   - Backend logs in terminal
   - Frontend Network tab (F12)
   - Check request/response in browser DevTools

---

## 🛑 Stopping the Application

**Method 1: Close Terminals**
- Close PowerShell windows running backend and frontend

**Method 2: Ctrl+C**
- Press `Ctrl+C` in each terminal window

**Method 3: Kill Processes**
```powershell
# Backend
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Frontend
netstat -ano | findstr :3000
taskkill /PID <PID> /F
```

---

## 📝 Daily Development Checklist

```
[ ] PostgreSQL is running
[ ] Navigate to backend folder
[ ] Activate virtual environment
[ ] Run: python main.py
[ ] Open new terminal
[ ] Navigate to frontend folder  
[ ] Run: npm run dev
[ ] Open http://localhost:3000
[ ] Check both terminals for errors
```

---

## 🎓 Learning Path

1. **Day 1:** Get everything running, analyze sample queries
2. **Day 2:** Try comparison feature with optimized queries
3. **Day 3:** Explore learning center, understand concepts
4. **Day 4:** Make UI changes in React components
5. **Day 5:** Add new API endpoint in backend
6. **Day 6:** Create custom visualization
7. **Day 7:** Deploy to production!

---

## 🚀 Ready to Go!

If you've followed all steps:

✅ Backend running on port 8000
✅ Frontend running on port 3000  
✅ Database loaded with sample data
✅ No errors in terminals

**You're ready to use the application!**

Open http://localhost:3000 and start optimizing queries! 🎉

---

## 💡 Pro Tips

1. **Keep terminals visible** - Watch for errors in real-time
2. **Use browser DevTools** - F12 for debugging
3. **Check API docs** - http://localhost:8000/docs for API testing
4. **Save frequently** - Both tools have auto-reload
5. **Use sample queries** - Located in `data/sample_queries.sql`

---

## 📞 Need Help?

- Review README_FULLSTACK.md for detailed info
- Check backend/README.md for API details
- Check frontend/README.md for UI details
- Look at terminal output for error messages
- Review browser console (F12) for frontend errors

**Happy Coding! 🚀**
