"""Plan comparison endpoints"""

from fastapi import APIRouter, HTTPException, Depends
from app.schemas import ComparisonRequest, ComparisonResponse
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../../../'))

from src.services.comparison import ComparisonService
from src.services.plan_extractor import PlanExtractorService
from src.data_access.db_connector import DatabaseConnector
from src.data_access.cache_manager import CacheManager
from app.core.config import settings

router = APIRouter()

comparison_service = None
plan_extractor = None


def get_comparison_service():
    """Initialize comparison service"""
    global comparison_service, plan_extractor
    
    if comparison_service is None:
        db_config = {
            'host': settings.DB_HOST,
            'port': settings.DB_PORT,
            'database': settings.DB_NAME,
            'user': settings.DB_USER,
            'password': settings.DB_PASSWORD
        }
        db = DatabaseConnector(db_config)
        plan_extractor = PlanExtractorService(db)
        comparison_service = ComparisonService()
    
    return comparison_service


@router.post("/compare", response_model=ComparisonResponse)
async def compare_plans(
    request: ComparisonRequest,
    service: ComparisonService = Depends(get_comparison_service)
):
    """
    Compare two execution plans side-by-side
    
    - **original_query**: Original SQL query
    - **optimized_query**: Optimized version of the query
    - **analyze**: Use EXPLAIN ANALYZE (executes both queries)
    - **beginner_mode**: Simple comparison explanations
    
    Returns detailed comparison with metrics and improvements
    """
    try:
        # Extract both plans
        original_plan = plan_extractor.extract_plan(
            query=request.original_query,
            analyze=request.analyze,
            use_cache=False
        )
        
        optimized_plan = plan_extractor.extract_plan(
            query=request.optimized_query,
            analyze=request.analyze,
            use_cache=False
        )
        
        if not original_plan or not optimized_plan:
            raise HTTPException(
                status_code=400,
                detail="Could not extract execution plans for one or both queries"
            )
        
        # Compare plans
        comparison_result = service.compare(original_plan, optimized_plan)
        
        # Calculate metrics
        cost_improvement = 0
        if comparison_result['summary']['original_cost'] > 0:
            cost_improvement = (
                (comparison_result['summary']['original_cost'] - comparison_result['summary']['optimized_cost'])
                / comparison_result['summary']['original_cost']
            ) * 100
        
        time_improvement = None
        if (comparison_result['summary'].get('original_time') and 
            comparison_result['summary'].get('optimized_time') and
            comparison_result['summary']['original_time'] > 0):
            time_improvement = (
                (comparison_result['summary']['original_time'] - comparison_result['summary']['optimized_time'])
                / comparison_result['summary']['original_time']
            ) * 100
        
        metrics = {
            "cost_before": comparison_result['summary']['original_cost'],
            "cost_after": comparison_result['summary']['optimized_cost'],
            "cost_improvement": cost_improvement,
            "time_before": comparison_result['summary'].get('original_time'),
            "time_after": comparison_result['summary'].get('optimized_time'),
            "time_improvement": time_improvement,
            "operations_before": comparison_result['summary']['original_operations'],
            "operations_after": comparison_result['summary']['optimized_operations']
        }
        
        # Generate comparison text
        comparison_text = service.generate_comparison_text(
            comparison_result,
            beginner_mode=request.beginner_mode
        )
        
        # Convert plans to response format
        from app.api.routes.query import convert_plan_to_response
        
        return ComparisonResponse(
            original_plan=convert_plan_to_response(original_plan),
            optimized_plan=convert_plan_to_response(optimized_plan),
            metrics=metrics,
            improvements=comparison_result.get('improvements', []),
            comparison_text=comparison_text
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Comparison failed: {str(e)}"
        )
