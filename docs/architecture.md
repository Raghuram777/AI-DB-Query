# System Architecture

## Overview

The AI Database Query Optimizer is built with a modular, layered architecture that separates concerns and promotes maintainability.

## Architecture Layers

### 1. Presentation Layer (UI)
- **Technology**: Streamlit
- **Location**: `app.py`, `ui/components/`
- **Responsibilities**:
  - User interaction
  - Input validation
  - Result visualization
  - Session management

### 2. Controller Layer
- **Location**: Embedded in `app.py`
- **Responsibilities**:
  - Request routing
  - Service orchestration
  - Error handling
  - State management

### 3. Service Layer
- **Location**: `src/services/`
- **Components**:
  - **QueryParserService**: Parses and validates SQL queries
  - **PlanExtractorService**: Extracts execution plans from database
  - **AntiPatternDetector**: Detects common query anti-patterns
  - **OptimizerService**: Generates optimization recommendations
  - **AIExplainerService**: Provides natural language explanations
  - **VisualizationService**: Creates interactive visualizations
  - **ComparisonService**: Compares execution plans
  - **LearningService**: Provides educational content

### 4. Data Access Layer
- **Location**: `src/data_access/`
- **Components**:
  - **DatabaseConnector**: Manages PostgreSQL connections
  - **CacheManager**: In-memory caching of plans and explanations

### 5. Model Layer
- **Location**: `src/models/`
- **Components**:
  - **QueryModel**: Represents parsed queries
  - **ExecutionPlan**: Represents execution plans
  - **PlanNode**: Represents plan tree nodes
  - **OptimizationResult**: Represents optimization recommendations

### 6. Utility Layer
- **Location**: `src/utils/`
- **Components**:
  - **Logger**: Centralized logging
  - **Validators**: Input validation
  - **Formatters**: Output formatting

## Data Flow

```
User Input (SQL Query)
    ↓
Query Parser → Validation
    ↓
Plan Extractor → EXPLAIN / EXPLAIN ANALYZE
    ↓
Anti-Pattern Detector ← Plan Analysis
    ↓
Optimizer → Recommendations
    ↓
AI Explainer → Natural Language
    ↓
Visualization → Interactive Charts
    ↓
User Interface → Display Results
```

## Design Patterns

### Singleton Pattern
- **CacheManager**: Single global cache instance
- **Logger**: Shared logging configuration

### Service Pattern
- Each service is independent and focused on a single responsibility
- Services can be tested in isolation

### Model-View-Controller (MVC)
- **Models**: Data structures in `src/models/`
- **Views**: Streamlit UI components
- **Controllers**: Logic in `app.py` and services

## Key Design Decisions

### Why PostgreSQL?
- Rich EXPLAIN output with JSON format
- Advanced query optimization
- Widely used in production

### Why Streamlit?
- Rapid development
- Python-native
- Built-in session management
- Easy deployment

### Why Plotly?
- Interactive visualizations
- Python integration
- Professional appearance
- Export capabilities

### Hybrid AI Approach
- **Rule-based**: Fast, deterministic, no API costs
- **LLM-enhanced**: Handles complex cases
- **Fallback**: Always works even without API

## Scalability Considerations

### Current Architecture
- Single-user application
- In-memory caching
- Direct database connections

### Potential Improvements
- Redis for distributed caching
- Connection pooling for multiple users
- Background task queue for long-running analyses
- Database abstraction for multi-DB support
- REST API for headless operation

## Security Considerations

### Implemented
- SQL injection prevention
- Query validation (SELECT-only)
- Connection parameter validation
- Error message sanitization

### For Production
- User authentication
- Role-based access control
- Query rate limiting
- Audit logging
- TLS/SSL for database connections

## Performance Optimizations

### Caching Strategy
- Cache execution plans (1 hour TTL)
- Cache AI explanations
- Cache table statistics

### Database Optimization
- Connection pooling
- Prepared statements for repeated queries
- Efficient JSON parsing

### UI Optimization
- Lazy loading of visualizations
- Progressive rendering for large plans
- Streamlit caching for expensive operations

## Testing Strategy

### Unit Tests
- Service layer logic
- Model validation
- Utility functions

### Integration Tests
- Database connectivity
- End-to-end query analysis
- API integration

### Manual Testing
- UI workflow
- Edge cases
- Performance benchmarks

## Deployment Options

### Local Development
```bash
streamlit run app.py
```

### Docker Deployment
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["streamlit", "run", "app.py"]
```

### Cloud Deployment
- **Streamlit Cloud**: Direct GitHub integration
- **AWS**: EC2 or ECS with RDS PostgreSQL
- **Azure**: App Service with Azure Database for PostgreSQL
- **GCP**: Cloud Run with Cloud SQL

## Monitoring and Logging

### Logging Levels
- **DEBUG**: Detailed diagnostic information
- **INFO**: General informational messages
- **WARNING**: Warning messages for issues
- **ERROR**: Error messages for failures

### Log Storage
- File-based logging with rotation
- Configurable log levels
- Structured log format

## Future Enhancements

### Planned Features
1. Multi-database support (MySQL, SQLite)
2. Query execution history with search
3. Saved optimization templates
4. Team collaboration features
5. Performance trend analysis
6. Automated testing suite for optimizations
7. Export reports to PDF/HTML
8. Custom anti-pattern rules
9. Query recommendation system
10. Integration with CI/CD pipelines

### Technical Improvements
1. GraphQL API
2. WebSocket for real-time updates
3. Machine learning for query prediction
4. Distributed tracing
5. Advanced caching strategies
