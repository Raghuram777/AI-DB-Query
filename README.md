# 🔍 AI-Assisted Interactive Database Query Optimizer Visualizer

A production-quality system that helps developers understand, optimize, and visualize PostgreSQL query execution plans using AI-powered explanations.

## 🎯 Features

### Core Capabilities
- ✅ **SQL Query Analysis** - Parse and validate SQL queries
- ✅ **Execution Plan Extraction** - Use EXPLAIN/EXPLAIN ANALYZE
- ✅ **Interactive Visualization** - Visual tree representation of plans
- ✅ **AI-Powered Explanations** - Simple language explanations
- ✅ **Anti-Pattern Detection** - Identify common query problems
- ✅ **Smart Optimizations** - Index and rewrite suggestions
- ✅ **Plan Comparison** - Before/after optimization comparison
- ✅ **Learning Mode** - Beginner-friendly educational content

### Anti-Patterns Detected
- `SELECT *` usage
- Missing `WHERE` clauses on large tables
- Cartesian joins
- Functions in `WHERE` preventing index usage
- Excessive nested subqueries
- Sequential scans on large tables

### Optimization Suggestions
- Index recommendations with DDL statements
- Query rewrite suggestions
- Join order optimization
- Partition suggestions for large tables
- Cost-benefit analysis

## 🏗️ Architecture

```
UI Layer (Streamlit)
    ↓
Controller Layer
    ↓
Service Layer (Parser, Extractor, AI, Optimizer, etc.)
    ↓
Data Access Layer (PostgreSQL, Cache)
```

## 📦 Installation

### Prerequisites
- Python 3.9+
- PostgreSQL 12+
- pip

### Setup Steps

1. **Clone the repository**
```bash
git clone <repository-url>
cd ai-db-query-optimizer
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your database credentials and API keys
```

5. **Update config.yaml**
Edit `config.yaml` with your database connection details.

6. **Setup test database** (Optional)
```bash
psql -U postgres -f data/test_database.sql
```

## 🚀 Usage

### Start the application
```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

### Basic Workflow

1. **Connect to Database** - Enter PostgreSQL credentials in sidebar
2. **Write Query** - Enter your SQL query in the editor
3. **Analyze** - Click "Analyze Query" to get execution plan
4. **Review** - See visualizations, AI explanations, and anti-patterns
5. **Optimize** - Apply suggested optimizations
6. **Compare** - Compare before/after execution plans

### Learning Mode

Toggle **Learning Mode** for:
- Beginner-friendly explanations
- Tooltips on technical terms
- Step-by-step execution flow
- Educational tips

## 📊 Example Queries

### Simple Query
```sql
SELECT * FROM users WHERE email = 'user@example.com';
```

### Join Query
```sql
SELECT u.name, o.total 
FROM users u 
JOIN orders o ON u.id = o.user_id 
WHERE o.status = 'completed';
```

### Complex Query with Subquery
```sql
SELECT u.name, 
       (SELECT COUNT(*) FROM orders WHERE user_id = u.id) as order_count
FROM users u
WHERE u.created_at > '2024-01-01';
```

## 🧪 Testing

Run tests:
```bash
pytest tests/ -v
```

Run with coverage:
```bash
pytest tests/ --cov=src --cov-report=html
```

## 📁 Project Structure

```
ai-db-query-optimizer/
├── app.py                    # Main Streamlit application
├── config.yaml               # Configuration file
├── requirements.txt          # Dependencies
├── src/                      # Source code
│   ├── controllers/          # Request handlers
│   ├── services/             # Business logic
│   ├── data_access/          # Database & cache
│   ├── models/               # Data models
│   └── utils/                # Helper functions
├── ui/                       # UI components
├── tests/                    # Test suite
├── data/                     # Sample data
└── docs/                     # Documentation
```

## 🔧 Configuration

### Database Settings
Edit `config.yaml`:
```yaml
database:
  host: localhost
  port: 5432
  database: your_db_name
  user: your_username
  password: your_password
```

### AI Provider
Choose your AI provider in `config.yaml`:
```yaml
ai:
  provider: openai  # or anthropic
  model: gpt-4o-mini
  api_key_env: OPENAI_API_KEY
```

## 🎓 Educational Use

This project is designed for:
- Final year academic projects
- Database course assignments
- Technical interviews preparation
- Hackathon submissions
- Learning query optimization

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## 📝 License

MIT License - feel free to use for academic and commercial projects.

## 🙏 Acknowledgments

- PostgreSQL Documentation
- Streamlit Framework
- OpenAI API
- Query optimization research papers

## 📧 Contact

For questions or issues, please open a GitHub issue.

---

**Built with ❤️ for database optimization education**
