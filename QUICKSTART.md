# Quick Start Guide

## 5-Minute Setup

### Step 1: Prerequisites Check (1 min)

```bash
# Check Python version (need 3.9+)
python --version

# Check PostgreSQL (need 12+)
psql --version
```

### Step 2: Install Application (2 min)

```bash
# Clone/download project
cd "d:\AI Database Query"

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
# source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Configure Database (1 min)

**Option A: Use Existing Database**
- Skip to Step 4

**Option B: Create Test Database**

```bash
# Create database
createdb testdb

# Load sample data
psql -U postgres -d testdb -f data/test_database.sql
```

### Step 4: Configure Application (30 sec)

```bash
# Copy environment template
copy .env.example .env

# Edit .env (optional - can configure in UI)
notepad .env
```

### Step 5: Launch! (30 sec)

```bash
streamlit run app.py
```

Browser opens automatically at `http://localhost:8501` 🎉

---

## First Query Analysis (2 minutes)

### 1. Connect to Database

In the sidebar:
- Enter your database credentials
- Click "Connect to Database"
- Wait for ✅ success message

### 2. Try a Sample Query

```sql
SELECT * FROM users WHERE email = 'user@example.com';
```

Click **🔍 Analyze Query**

### 3. Review Results

You'll see:
- **Metrics**: Cost, time, operations
- **AI Explanation**: What the query does
- **Anti-Patterns**: Issues detected (SELECT *)
- **Recommendations**: Suggested improvements

### 4. Enable Learning Mode

Toggle **Enable Beginner Mode** in sidebar for simpler explanations.

---

## Common First-Time Issues

### "Database connection refused"

**Solution:**
```bash
# Start PostgreSQL
# Windows:
net start postgresql-x64-14
# Mac:
brew services start postgresql
# Linux:
sudo systemctl start postgresql
```

### "Module not found"

**Solution:**
```bash
# Reinstall dependencies
pip install -r requirements.txt --upgrade
```

### "Port 8501 already in use"

**Solution:**
```bash
# Use different port
streamlit run app.py --server.port 8502
```

---

## What to Try Next

### 1. Anti-Pattern Detection
Try this query (has multiple issues):
```sql
SELECT * FROM users WHERE UPPER(email) LIKE '%EXAMPLE%';
```

### 2. Index Recommendations
Try this query:
```sql
SELECT * FROM users WHERE age > 30 ORDER BY age;
```

### 3. Query Comparison
1. Analyze original query
2. Follow index recommendation
3. Create the suggested index
4. Analyze again
5. Go to Comparison tab

### 4. Learning Center
- Browse the **📚 Learning Center** tab
- Search for concepts like "Sequential Scan"
- Read step-by-step execution

---

## Project Structure Overview

```
ai-db-query-optimizer/
├── app.py                 ← Main application (START HERE)
├── config.yaml            ← Configuration
├── requirements.txt       ← Dependencies
│
├── src/                   ← Core logic
│   ├── services/          ← Business logic
│   ├── models/            ← Data structures
│   ├── data_access/       ← Database layer
│   └── utils/             ← Helpers
│
├── data/                  ← Sample data
│   ├── test_database.sql  ← Database schema
│   └── sample_queries.sql ← Example queries
│
├── docs/                  ← Documentation
│   ├── user_guide.md      ← Detailed guide
│   └── architecture.md    ← Technical docs
│
└── logs/                  ← Application logs
```

---

## Quick Configuration Reference

### Database Settings (config.yaml)

```yaml
database:
  host: localhost
  port: 5432
  database: testdb
  user: postgres
  password: your_password
```

### Application Settings

```yaml
app:
  max_query_length: 10000   # Max query size
  enable_caching: true       # Cache execution plans
  cache_ttl: 3600           # Cache lifetime (seconds)
```

### Anti-Pattern Detection

```yaml
anti_patterns:
  check_select_star: true          # Warn about SELECT *
  check_missing_where: true        # Warn about no WHERE
  check_cartesian_joins: true      # Detect cross joins
  seq_scan_row_threshold: 10000    # Warn if seq scan > rows
```

---

## Development Tips

### Running with Debug Logging

```yaml
# config.yaml
logging:
  level: DEBUG
```

```bash
streamlit run app.py
```

Check `logs/app.log` for detailed logs.

### Testing Database Connection

```bash
# Test from command line
psql -h localhost -U postgres -d testdb -c "SELECT 1"
```

### Updating Dependencies

```bash
pip install -r requirements.txt --upgrade
```

### Clearing Cache

```python
# In Streamlit app, add button:
if st.button("Clear Cache"):
    st.cache_data.clear()
```

---

## Production Deployment

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0"]
```

```bash
docker build -t query-optimizer .
docker run -p 8501:8501 query-optimizer
```

### Streamlit Cloud

1. Push to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect repository
4. Deploy!

---

## Troubleshooting Quick Fixes

| Issue | Quick Fix |
|-------|-----------|
| App won't start | `pip install -r requirements.txt` |
| Can't connect to DB | Check PostgreSQL is running |
| Visualizations broken | Clear browser cache, refresh |
| Slow performance | Reduce query complexity, check DB |
| Import errors | Activate virtual environment |
| Config not loading | Check `config.yaml` syntax (use YAML validator) |

---

## Getting Help

### Check Logs
```bash
# View recent errors
tail -50 logs/app.log

# Watch logs in real-time
tail -f logs/app.log
```

### Enable Debug Mode
Set `logging: level: DEBUG` in `config.yaml`

### Test Components

```python
# Test database connection
from src.data_access.db_connector import DatabaseConnector

db = DatabaseConnector()
success, error = db.test_connection()
print(f"Success: {success}, Error: {error}")
```

---

## Next Steps

1. ✅ **Setup Complete** - Application running
2. 📖 **Read User Guide** - `docs/user_guide.md`
3. 🧪 **Try Sample Queries** - `data/sample_queries.sql`
4. 🎓 **Learn Concepts** - Use Learning Center
5. 🚀 **Optimize Real Queries** - Use your own database

---

## Resources

- **User Guide**: `docs/user_guide.md` - Detailed usage instructions
- **Architecture**: `docs/architecture.md` - Technical details
- **Sample Data**: `data/test_database.sql` - Test database
- **Sample Queries**: `data/sample_queries.sql` - Example queries

---

**🎉 You're all set! Start optimizing your queries!**

For questions or issues, check the documentation or open a GitHub issue.
