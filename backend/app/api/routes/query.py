"""Query analysis endpoints"""

from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import JSONResponse
from app.schemas import (
    QueryAnalysisRequest,
    QueryAnalysisResponse,
    ErrorResponse
)
import sys
import os

# Add parent directories to path to import from src
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../../../'))

from src.services.query_parser import QueryParserService
from src.services.plan_extractor import PlanExtractorService
from src.services.anti_pattern_detector import AntiPatternDetector
from src.services.optimizer import OptimizerService
from src.services.ai_explainer import AIExplainerService
from src.data_access.db_connector import DatabaseConnector
from src.data_access.cache_manager import CacheManager
from app.core.config import settings

router = APIRouter()

# Initialize services (these will be dependency-injected)
db_connector = None
parser_service = None
plan_extractor = None
anti_pattern_detector = None
optimizer_service = None
ai_explainer = None


def get_db_connector():
    """Dependency to get database connector"""
    global db_connector
    if db_connector is None:
        db_config = {
            'host': settings.DB_HOST,
            'port': settings.DB_PORT,
            'database': settings.DB_NAME,
            'user': settings.DB_USER,
            'password': settings.DB_PASSWORD
        }
        db_connector = DatabaseConnector(db_config)
    return db_connector


def get_services(db: DatabaseConnector = Depends(get_db_connector)):
    """Initialize all services"""
    global parser_service, plan_extractor, anti_pattern_detector, optimizer_service, ai_explainer
    
    if parser_service is None:
        parser_service = QueryParserService()
    if plan_extractor is None:
        plan_extractor = PlanExtractorService(db)
    if anti_pattern_detector is None:
        anti_pattern_detector = AntiPatternDetector(db)
    if optimizer_service is None:
        optimizer_service = OptimizerService(db)
    if ai_explainer is None:
        ai_explainer = AIExplainerService(
            use_llm=bool(settings.OPENAI_API_KEY),
            api_key=settings.OPENAI_API_KEY if settings.OPENAI_API_KEY else None
        )
    
    return {
        'parser': parser_service,
        'extractor': plan_extractor,
        'detector': anti_pattern_detector,
        'optimizer': optimizer_service,
        'explainer': ai_explainer
    }


@router.post("/analyze", response_model=QueryAnalysisResponse)
async def analyze_query(
    request: QueryAnalysisRequest,
    services: dict = Depends(get_services)
):
    """
    Analyze SQL query and return comprehensive results
    
    - **query**: SQL query to analyze
    - **analyze**: Use EXPLAIN ANALYZE (executes query)
    - **beginner_mode**: Simple explanations for beginners
    - **use_cache**: Use cached results if available
    
    Returns execution plan, AI explanation, anti-patterns, and optimization suggestions
    """
    try:
        # Parse query
        query_model = services['parser'].parse(request.query)
        
        if not query_model.is_valid:
            return QueryAnalysisResponse(
                query=request.query,
                is_valid=False,
                validation_message=query_model.validation_message,
                complexity="",
                tables=[]
            )
        
        # Get complexity
        complexity = services['parser'].get_query_complexity(query_model)
        
        # Extract execution plan
        execution_plan = services['extractor'].extract_plan(
            query=request.query,
            analyze=request.analyze,
            use_cache=request.use_cache
        )
        
        # Convert execution plan to response format
        plan_response = convert_plan_to_response(execution_plan) if execution_plan else None
        
        # Get AI explanation
        ai_explanation = None
        if execution_plan:
            explanation = services['explainer'].explain_plan(
                execution_plan,
                beginner_mode=request.beginner_mode
            )
            ai_explanation = {
                "overview": explanation.get("overview", ""),
                "execution_flow": explanation.get("execution_flow", ""),
                "key_operations": explanation.get("key_operations", []),
                "performance_insights": explanation.get("performance_insights", []),
                "detailed_explanation": explanation.get("detailed_explanation")
            }
        
        # Detect anti-patterns
        anti_patterns = []
        if execution_plan:
            detected = services['detector'].detect(query_model, execution_plan)
            anti_patterns = [
                {
                    "pattern_type": ap.pattern_type,
                    "severity": ap.severity.value,
                    "description": ap.description,
                    "recommendation": ap.recommendation,
                    "impact": ap.impact,
                    "location": ap.location
                }
                for ap in detected
            ]
        
        # Get optimization suggestions
        optimization = None
        if execution_plan:
            opt_result = services['optimizer'].optimize(query_model, execution_plan)
            optimization = {
                "anti_patterns": anti_patterns,
                "index_recommendations": [
                    {
                        "table": idx.table,
                        "columns": idx.columns,
                        "index_type": idx.index_type,
                        "reason": idx.reason,
                        "ddl": idx.ddl,
                        "estimated_benefit": idx.estimated_benefit,
                        "priority": idx.priority.value
                    }
                    for idx in opt_result.index_recommendations
                ],
                "query_rewrites": [
                    {
                        "original": rw.original,
                        "rewritten": rw.rewritten,
                        "reason": rw.reason,
                        "benefit": rw.benefit
                    }
                    for rw in opt_result.query_rewrites
                ],
                "general_recommendations": opt_result.general_recommendations
            }
        
        return QueryAnalysisResponse(
            query=request.query,
            is_valid=True,
            validation_message=None,
            complexity=complexity,
            tables=query_model.tables,
            execution_plan=plan_response,
            ai_explanation=ai_explanation,
            optimization=optimization
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}"
        )


def convert_plan_to_response(execution_plan):
    """Convert ExecutionPlan model to API response format"""
    
    def convert_node(node):
        """Recursively convert plan nodes"""
        return {
            "node_type": node.node_type,
            "relation_name": node.relation_name,
            "alias": node.alias,
            "startup_cost": node.startup_cost,
            "total_cost": node.total_cost,
            "plan_rows": node.plan_rows,
            "plan_width": node.plan_width,
            "actual_time_first": node.actual_time_first,
            "actual_time_last": node.actual_time_last,
            "actual_rows": node.actual_rows,
            "actual_loops": node.actual_loops,
            "filter": node.filter_condition,
            "rows_removed_by_filter": node.rows_removed_by_filter,
            "join_type": node.join_type,
            "index_name": node.index_name,
            "index_cond": node.index_cond,
            "children": [convert_node(child) for child in node.children]
        }
    
    return {
        "root": convert_node(execution_plan.root),
        "total_cost": execution_plan.total_cost,
        "total_time": execution_plan.total_time,
        "total_rows": execution_plan.total_rows,
        "planning_time": execution_plan.planning_time,
        "execution_time": execution_plan.execution_time,
        "triggers": execution_plan.triggers
    }


@router.get("/validate")
async def validate_query(
    query: str,
    services: dict = Depends(get_services)
):
    """
    Validate SQL query without full analysis
    
    Quick validation endpoint that checks query syntax and security
    """
    try:
        query_model = services['parser'].parse(query)
        
        return {
            "is_valid": query_model.is_valid,
            "message": query_model.validation_message,
            "has_security_issues": query_model.has_security_issues,
            "tables": query_model.tables
        }
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Validation failed: {str(e)}"
        )
