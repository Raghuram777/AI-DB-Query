# User Guide - AI Database Query Optimizer

## Table of Contents
1. [Getting Started](#getting-started)
2. [Connecting to Database](#connecting-to-database)
3. [Analyzing Queries](#analyzing-queries)
4. [Understanding Results](#understanding-results)
5. [Using Learning Mode](#using-learning-mode)
6. [Applying Optimizations](#applying-optimizations)
7. [Comparing Plans](#comparing-plans)
8. [Troubleshooting](#troubleshooting)

## Getting Started

### Installation

1. **Install Python 3.9+**
   - Download from [python.org](https://python.org)
   - Verify: `python --version`

2. **Clone or download the project**
   ```bash
   git clone <repository-url>
   cd ai-db-query-optimizer
   ```

3. **Create virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   source venv/bin/activate  # Mac/Linux
   ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Configure environment**
   ```bash
   copy .env.example .env
   # Edit .env with your settings
   ```

6. **Run the application**
   ```bash
   streamlit run app.py
   ```

The application will open in your browser at `http://localhost:8501`

## Connecting to Database

### Step 1: Open Sidebar Configuration

Click the **⚙️ Configuration** section in the sidebar.

### Step 2: Enter Database Credentials

Fill in the connection details:
- **Host**: Database server address (e.g., `localhost`, `db.example.com`)
- **Port**: PostgreSQL port (default: `5432`)
- **Database**: Database name
- **User**: Your database username
- **Password**: Your database password

### Step 3: Test Connection

Click **Connect to Database** button.

**Success**: You'll see ✅ "Connected successfully!" and a green "🟢 Database Connected" indicator.

**Failure**: Check the error message and verify your credentials.

### Common Connection Issues

**"Connection refused"**
- Ensure PostgreSQL is running
- Check firewall settings
- Verify port is accessible

**"Authentication failed"**
- Double-check username and password
- Verify user has necessary permissions

**"Database does not exist"**
- Confirm database name spelling
- Ensure database exists: `psql -l`

## Analyzing Queries

### Writing Your Query

1. Navigate to the **📝 Query Analysis** tab
2. Enter your SQL query in the text area
3. Or click **📋 Sample Queries** to see examples

### Analysis Options

**🔍 Analyze Query** (Recommended for beginners)
- Uses `EXPLAIN` (doesn't execute query)
- Shows estimated costs and plans
- Safe to use on production databases
- Fast analysis

**⚡ Analyze with Execution**
- Uses `EXPLAIN ANALYZE` (executes query)
- Shows actual execution times
- **Warning**: Modifies data if query has side effects
- Use only with SELECT queries

### Query Guidelines

**✅ Supported**
- SELECT statements
- JOINs (INNER, LEFT, RIGHT)
- WHERE clauses
- GROUP BY, ORDER BY
- Subqueries
- CTEs (WITH clauses)

**❌ Not Supported**
- INSERT, UPDATE, DELETE
- DDL statements (CREATE, DROP, ALTER)
- Multi-statement queries

## Understanding Results

### Key Metrics

**Total Cost**
- Estimated work required by query
- Lower is better
- Relative measure (not time)

**Execution Time**
- Actual time to run query (if ANALYZE used)
- Measured in milliseconds

**Operations**
- Number of steps in execution plan
- More operations = more complex

**Anti-Patterns**
- Number of detected issues
- Review and address these first

### AI Explanation

The AI Explanation section provides:
- **Overview**: High-level summary
- **Execution Flow**: Step-by-step breakdown
- **Key Operations**: Important steps highlighted
- **Performance Insights**: Optimization tips

### Anti-Patterns

Each detected anti-pattern shows:
- **Severity**: Critical, High, Medium, Low
- **Description**: What the issue is
- **Impact**: How it affects performance
- **Recommendation**: How to fix it
- **Example**: Code snippet for fix

### Index Recommendations

For each recommended index:
- **Priority**: How important it is
- **Reason**: Why it's needed
- **Expected Benefit**: Performance improvement
- **DDL Statement**: SQL to create index

**Applying an Index**
1. Copy the CREATE INDEX statement
2. Run it on your database
3. Re-analyze your query
4. Compare the results

### Query Rewrites

Suggested query modifications:
- **Optimization Type**: Category of change
- **Reason**: Why it helps
- **Expected Improvement**: Benefit
- **Rewritten Query**: Modified SQL

## Using Learning Mode

### Enabling Learning Mode

1. Open sidebar
2. Find **Learning Mode** section
3. Toggle **Enable Beginner Mode**

### What Changes in Learning Mode?

**Simpler Language**
- Technical terms explained simply
- Analogies used for complex concepts
- Less jargon

**More Context**
- Additional explanations
- Visual indicators (✅ ❌ ⚠️)
- Helpful tips

**Educational Content**
- Glossary tooltips
- Step-by-step walkthroughs
- Learning tips specific to your query

### Learning Center Tab

Navigate to **📚 Learning Center** for:

**Concept Glossary**
- Search for database terms
- Simple and detailed explanations
- When each operation is used
- Performance implications

**Browse All Concepts**
- Complete list of database operations
- Quick reference guide

**Tips for Your Query**
- Custom tips based on your analysis
- Performance advice
- Best practices

**Step-by-Step Execution**
- Detailed breakdown of each operation
- What each step does
- Why it's necessary
- Cost and row estimates

## Applying Optimizations

### Process Overview

1. **Analyze original query** → Identify issues
2. **Review recommendations** → Understand suggestions
3. **Apply changes** → Create indexes or rewrite query
4. **Re-analyze** → Verify improvements
5. **Compare plans** → See the difference

### Adding Indexes

1. Find index recommendation
2. Copy the CREATE INDEX statement
3. Run it on your database:
   ```sql
   CREATE INDEX idx_users_city ON users(city);
   ```
4. Update table statistics:
   ```sql
   ANALYZE users;
   ```
5. Re-analyze your query

### Rewriting Queries

**Example: Replace SELECT ***
```sql
-- Before
SELECT * FROM users WHERE city = 'New York';

-- After
SELECT id, name, email FROM users WHERE city = 'New York';
```

**Example: Fix Function in WHERE**
```sql
-- Before (prevents index use)
SELECT * FROM users WHERE UPPER(email) = 'USER@EXAMPLE.COM';

-- After (allows index use)
SELECT * FROM users WHERE email = 'user@example.com';
```

**Example: Use IN instead of OR**
```sql
-- Before
SELECT * FROM orders WHERE status = 'pending' OR status = 'processing';

-- After (better optimization)
SELECT * FROM orders WHERE status IN ('pending', 'processing');
```

## Comparing Plans

### Creating a Comparison

1. Analyze your original query
2. Apply optimizations (indexes or rewrites)
3. Analyze the optimized query
4. Go to **🔄 Comparison** tab
5. View the side-by-side comparison

### Comparison Metrics

**Cost Comparison**
- Original vs Optimized cost
- Percentage improvement
- Is it better? (✅ or ❌)

**Time Comparison**
- Original vs Optimized execution time
- Actual speedup
- Time saved

**Operation Changes**
- What operations were added/removed
- Scan type improvements
- Join optimizations

**Improvements List**
- Specific improvements detected
- Visual indicators
- Percentage gains

### Interpreting Results

**Good Optimization**
- Cost reduced by 20%+
- Sequential scans eliminated
- Index scans increased
- Execution time improved

**No Improvement**
- Query was already optimal
- Indexes didn't help (small tables)
- Different plan, similar cost

**Worse Performance**
- Check if indexes are being used
- Verify statistics are updated
- Consider query complexity

## Troubleshooting

### Query Analysis Fails

**"Query validation failed"**
- Check SQL syntax
- Ensure only SELECT queries
- Remove semicolons at end

**"Parsing error"**
- Complex query syntax issue
- Simplify query to test
- Check for unsupported features

**"Execution failed"**
- Database connection lost
- Permissions issue
- Invalid table/column names

### Visualizations Not Showing

**Empty visualization**
- Query may not have execution plan
- Check if query ran successfully
- Try analyzing again

**Graph looks wrong**
- Complex plan structure
- Zoom in/out on the graph
- Check browser console for errors

### Performance Issues

**Application is slow**
- Large execution plans
- Database is slow to respond
- Clear cache and retry

**Visualizations lag**
- Many operations in plan
- Browser memory constraints
- Close other tabs

### Database Issues

**Connection keeps dropping**
- Check network stability
- Increase connection timeout
- Verify database is accessible

**"Too many connections"**
- Close and reopen application
- Check database connection limit
- Kill idle connections

### Getting Help

**Check Logs**
```bash
# View application logs
tail -f logs/app.log
```

**Debug Mode**
Edit `config.yaml`:
```yaml
logging:
  level: DEBUG
```

**Common Solutions**
1. Restart application
2. Reconnect to database
3. Clear browser cache
4. Update dependencies: `pip install -r requirements.txt --upgrade`

## Tips and Best Practices

### Query Optimization Tips

1. **Start Small**: Test with LIMIT first
2. **Use Indexes Wisely**: Don't over-index
3. **Keep Statistics Updated**: Run ANALYZE regularly
4. **Profile First**: Measure before optimizing
5. **Test Changes**: Always verify improvements

### Application Tips

1. **Use Learning Mode**: Great for beginners
2. **Save Important Queries**: Copy to external file
3. **Document Changes**: Note what optimizations worked
4. **Compare Before/After**: Always measure impact
5. **Use Sample Data**: Test with test database first

### Security Reminders

1. **Don't Share Credentials**: Keep passwords private
2. **Use Read-Only User**: For analysis only
3. **Test on Non-Production**: When possible
4. **Review Queries**: Before executing optimizations
5. **Backup First**: Before creating indexes

## Keyboard Shortcuts

- **Ctrl+Enter**: Submit query (when in text area)
- **Ctrl+/** in query: Comment/uncomment
- **Escape**: Close modals/expanders

## Next Steps

1. **Practice**: Try sample queries
2. **Learn**: Read glossary entries
3. **Optimize**: Apply recommendations
4. **Share**: Document your findings
5. **Contribute**: Report issues or suggestions

---

**Need more help?** Check the documentation or open an issue on GitHub.
