"""Learning mode endpoints"""

from fastapi import APIRouter, HTTPException, Query
from app.schemas import LearningConceptRequest, LearningConceptResponse
from typing import List
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../../../'))

from src.services.learning import LearningService

router = APIRouter()

learning_service = LearningService()


@router.get("/concepts", response_model=List[str])
async def get_all_concepts():
    """
    Get list of all available learning concepts
    
    Returns a list of database concept names that can be explained
    """
    return list(learning_service.GLOSSARY.keys())


@router.get("/concept/{concept_name}", response_model=LearningConceptResponse)
async def get_concept(
    concept_name: str,
    detail_level: str = Query("simple", regex="^(simple|detailed)$")
):
    """
    Get explanation for a specific database concept
    
    - **concept_name**: Name of the concept (e.g., 'Sequential Scan')
    - **detail_level**: 'simple' or 'detailed' explanation
    
    Returns concept explanation with examples and related concepts
    """
    try:
        explanation = learning_service.explain_concept(concept_name, detail_level)
        
        if not explanation:
            raise HTTPException(
                status_code=404,
                detail=f"Concept '{concept_name}' not found"
            )
        
        # Get related concepts
        glossary_entry = learning_service.GLOSSARY.get(concept_name, {})
        related = glossary_entry.get('related', [])
        
        return LearningConceptResponse(
            concept=concept_name,
            simple_explanation=explanation['simple'] if isinstance(explanation, dict) else explanation,
            detailed_explanation=explanation.get('detailed') if isinstance(explanation, dict) else None,
            example=glossary_entry.get('example'),
            related_concepts=related
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get concept: {str(e)}"
        )


@router.get("/search")
async def search_concepts(
    query: str = Query(..., min_length=2),
    limit: int = Query(10, ge=1, le=50)
):
    """
    Search for concepts by keyword
    
    - **query**: Search term
    - **limit**: Maximum results to return
    
    Returns matching concepts with relevance scores
    """
    try:
        results = learning_service.search_glossary(query)
        return results[:limit]
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(e)}"
        )


@router.get("/tips")
async def get_learning_tips(
    node_type: str = Query(None, description="Optional: Filter tips by execution plan node type")
):
    """
    Get general learning tips for query optimization
    
    Optionally filtered by node type from an execution plan
    """
    try:
        # If node_type provided, create a simple mock plan node
        tips = []
        if node_type:
            from src.models.plan_model import PlanNode, ExecutionPlan
            mock_node = PlanNode(
                node_type=node_type,
                startup_cost=1.0,
                total_cost=10.0,
                plan_rows=100,
                plan_width=50
            )
            mock_plan = ExecutionPlan(
                root=mock_node,
                total_cost=10.0
            )
            tips = learning_service.generate_learning_tips(mock_plan)
        else:
            # Return general tips
            tips = [
                "Start by analyzing the most expensive operations in your query",
                "Look for sequential scans on large tables – they often benefit from indexes",
                "Nested loops on large datasets can be slow – consider hash joins",
                "Use EXPLAIN ANALYZE to get actual execution times",
                "Filter early: apply WHERE conditions before joining tables"
            ]
        
        return {"tips": tips}
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get tips: {str(e)}"
        )


@router.get("/glossary")
async def get_full_glossary():
    """
    Get complete glossary of database concepts
    
    Returns all concepts with their simple explanations
    """
    try:
        glossary_data = {}
        for concept, data in learning_service.GLOSSARY.items():
            glossary_data[concept] = {
                "simple": data.get('simple', ''),
                "example": data.get('example', ''),
                "related": data.get('related', [])
            }
        
        return glossary_data
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get glossary: {str(e)}"
        )
