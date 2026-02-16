"""Pydantic schemas for API request/response validation"""

from pydantic import BaseModel, Field, validator
from typing import List, Dict, Any, Optional
from enum import Enum
from datetime import datetime


# ==================== Enums ====================

class SeverityLevel(str, Enum):
    """Severity levels for anti-patterns"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class NodeType(str, Enum):
    """Execution plan node types"""
    SEQ_SCAN = "Seq Scan"
    INDEX_SCAN = "Index Scan"
    INDEX_ONLY_SCAN = "Index Only Scan"
    BITMAP_INDEX_SCAN = "Bitmap Index Scan"
    BITMAP_HEAP_SCAN = "Bitmap Heap Scan"
    NESTED_LOOP = "Nested Loop"
    HASH_JOIN = "Hash Join"
    MERGE_JOIN = "Merge Join"
    HASH = "Hash"
    SORT = "Sort"
    AGGREGATE = "Aggregate"
    LIMIT = "Limit"


# ==================== Request Schemas ====================

class DatabaseConnectionRequest(BaseModel):
    """Database connection credentials"""
    host: str = Field(..., description="Database host")
    port: int = Field(5432, description="Database port", ge=1, le=65535)
    database: str = Field(..., description="Database name")
    user: str = Field(..., description="Database user")
    password: str = Field(..., description="Database password")


class QueryAnalysisRequest(BaseModel):
    """Request for query analysis"""
    query: str = Field(..., description="SQL query to analyze", min_length=1, max_length=100000)
    analyze: bool = Field(True, description="Use EXPLAIN ANALYZE (executes query)")
    beginner_mode: bool = Field(False, description="Simple explanations for beginners")
    use_cache: bool = Field(True, description="Use cached results if available")
    
    @validator('query')
    def validate_query(cls, v):
        """Validate query is not empty"""
        if not v.strip():
            raise ValueError("Query cannot be empty")
        return v.strip()


class ComparisonRequest(BaseModel):
    """Request for plan comparison"""
    original_query: str = Field(..., description="Original SQL query")
    optimized_query: str = Field(..., description="Optimized SQL query")
    analyze: bool = Field(True, description="Use EXPLAIN ANALYZE")
    beginner_mode: bool = Field(False, description="Simple comparison text")


class LearningConceptRequest(BaseModel):
    """Request for learning concept explanation"""
    concept: str = Field(..., description="Concept name (e.g., 'Sequential Scan')")
    detail_level: str = Field("simple", description="Detail level: 'simple' or 'detailed'")


# ==================== Response Schemas ====================

class PlanNodeResponse(BaseModel):
    """Execution plan node"""
    node_type: str = Field(..., description="Node type (e.g., 'Seq Scan')")
    relation_name: Optional[str] = Field(None, description="Table name if applicable")
    alias: Optional[str] = Field(None, description="Table alias")
    startup_cost: float = Field(0.0, description="Startup cost")
    total_cost: float = Field(0.0, description="Total cost")
    plan_rows: int = Field(0, description="Estimated rows")
    plan_width: int = Field(0, description="Estimated row width in bytes")
    actual_time_first: Optional[float] = Field(None, description="Actual time to first row (ms)")
    actual_time_last: Optional[float] = Field(None, description="Actual time to last row (ms)")
    actual_rows: Optional[int] = Field(None, description="Actual rows returned")
    actual_loops: Optional[int] = Field(None, description="Number of loops")
    filter: Optional[str] = Field(None, description="Filter condition")
    rows_removed_by_filter: Optional[int] = Field(None, description="Rows filtered out")
    join_type: Optional[str] = Field(None, description="Join type")
    index_name: Optional[str] = Field(None, description="Index used")
    index_cond: Optional[str] = Field(None, description="Index condition")
    children: List['PlanNodeResponse'] = Field(default_factory=list, description="Child nodes")
    
    class Config:
        from_attributes = True


# Enable self-reference for recursive model
PlanNodeResponse.model_rebuild()


class ExecutionPlanResponse(BaseModel):
    """Complete execution plan"""
    root: PlanNodeResponse = Field(..., description="Root node of plan tree")
    total_cost: float = Field(..., description="Total estimated cost")
    total_time: Optional[float] = Field(None, description="Total actual time (ms)")
    total_rows: Optional[int] = Field(None, description="Total actual rows")
    planning_time: Optional[float] = Field(None, description="Planning time (ms)")
    execution_time: Optional[float] = Field(None, description="Execution time (ms)")
    triggers: List[Dict[str, Any]] = Field(default_factory=list, description="Trigger information")


class AntiPatternResponse(BaseModel):
    """Anti-pattern detection result"""
    pattern_type: str = Field(..., description="Type of anti-pattern")
    severity: SeverityLevel = Field(..., description="Severity level")
    description: str = Field(..., description="Description of the issue")
    recommendation: str = Field(..., description="How to fix it")
    impact: str = Field(..., description="Performance impact estimate")
    location: Optional[str] = Field(None, description="Query location if applicable")


class IndexRecommendationResponse(BaseModel):
    """Index recommendation"""
    table: str = Field(..., description="Table name")
    columns: List[str] = Field(..., description="Columns for index")
    index_type: str = Field("btree", description="Index type (btree, hash, etc.)")
    reason: str = Field(..., description="Why this index is recommended")
    ddl: str = Field(..., description="CREATE INDEX statement")
    estimated_benefit: str = Field(..., description="Estimated performance benefit")
    priority: SeverityLevel = Field(..., description="Priority level")


class QueryRewriteResponse(BaseModel):
    """Query rewrite suggestion"""
    original: str = Field(..., description="Original query part")
    rewritten: str = Field(..., description="Suggested rewrite")
    reason: str = Field(..., description="Why this rewrite is better")
    benefit: str = Field(..., description="Expected benefit")


class OptimizationResultResponse(BaseModel):
    """Complete optimization result"""
    anti_patterns: List[AntiPatternResponse] = Field(default_factory=list)
    index_recommendations: List[IndexRecommendationResponse] = Field(default_factory=list)
    query_rewrites: List[QueryRewriteResponse] = Field(default_factory=list)
    general_recommendations: List[str] = Field(default_factory=list)


class AIExplanationResponse(BaseModel):
    """AI-generated explanation"""
    overview: str = Field(..., description="High-level overview")
    execution_flow: str = Field(..., description="How query executes")
    key_operations: List[str] = Field(..., description="Important operations")
    performance_insights: List[str] = Field(..., description="Performance findings")
    detailed_explanation: Optional[str] = Field(None, description="Detailed node-by-node explanation")


class QueryAnalysisResponse(BaseModel):
    """Complete query analysis response"""
    query: str = Field(..., description="Original query")
    is_valid: bool = Field(..., description="Query validity")
    validation_message: Optional[str] = Field(None, description="Validation error if invalid")
    complexity: str = Field(..., description="Query complexity (Simple/Medium/Complex)")
    tables: List[str] = Field(default_factory=list, description="Tables involved")
    execution_plan: Optional[ExecutionPlanResponse] = Field(None, description="Execution plan")
    ai_explanation: Optional[AIExplanationResponse] = Field(None, description="AI explanation")
    optimization: Optional[OptimizationResultResponse] = Field(None, description="Optimization suggestions")
    analyzed_at: datetime = Field(default_factory=datetime.utcnow, description="Analysis timestamp")


class ComparisonMetrics(BaseModel):
    """Comparison metrics"""
    cost_before: float
    cost_after: float
    cost_improvement: float
    time_before: Optional[float] = None
    time_after: Optional[float] = None
    time_improvement: Optional[float] = None
    operations_before: int
    operations_after: int


class ComparisonResponse(BaseModel):
    """Plan comparison response"""
    original_plan: ExecutionPlanResponse
    optimized_plan: ExecutionPlanResponse
    metrics: ComparisonMetrics
    improvements: List[str] = Field(default_factory=list)
    comparison_text: str


class LearningConceptResponse(BaseModel):
    """Learning concept explanation"""
    concept: str
    simple_explanation: str
    detailed_explanation: Optional[str] = None
    example: Optional[str] = None
    related_concepts: List[str] = Field(default_factory=list)


class HealthCheckResponse(BaseModel):
    """Health check response"""
    status: str = "healthy"
    version: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ErrorResponse(BaseModel):
    """Error response"""
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
