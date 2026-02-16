"""
Plan Extractor Service - Extracts and parses execution plans
"""

from typing import Dict, Any, Optional
import json
import uuid
from src.models.plan_model import ExecutionPlan, PlanNode
from src.data_access.db_connector import DatabaseConnector
from src.data_access.cache_manager import get_cache
from src.utils.logger import get_logger

logger = get_logger(__name__)


class PlanExtractorService:
    """
    Service for extracting and parsing query execution plans.
    """
    
    def __init__(self, db_connector: DatabaseConnector):
        """
        Initialize plan extractor service.
        
        Args:
            db_connector: Database connector instance
        """
        self.db_connector = db_connector
        self.cache = get_cache()
        logger.info("Plan extractor service initialized")
    
    def extract_plan(self, query: str, analyze: bool = False, use_cache: bool = True) -> ExecutionPlan:
        """
        Extract execution plan for a query.
        
        Args:
            query: SQL query string
            analyze: If True, use EXPLAIN ANALYZE (executes query)
            use_cache: If True, check cache first
            
        Returns:
            ExecutionPlan instance
        """
        logger.info(f"Extracting execution plan (analyze={analyze})")
        
        # Check cache
        cache_key = f"plan_{'analyze' if analyze else 'explain'}"
        if use_cache:
            cached_plan = self.cache.get(query, prefix=cache_key)
            if cached_plan:
                logger.info("Returning cached execution plan")
                return cached_plan
        
        try:
            # Execute EXPLAIN
            raw_plan = self.db_connector.execute_explain(query, analyze=analyze)
            
            # Parse plan
            execution_plan = self._parse_plan(raw_plan, query)
            
            # Cache result
            if use_cache:
                self.cache.set(query, execution_plan, prefix=cache_key)
            
            logger.info("Execution plan extracted successfully")
            return execution_plan
            
        except Exception as e:
            logger.error(f"Failed to extract execution plan: {e}")
            raise
    
    def _parse_plan(self, raw_plan: Dict[str, Any], query: str) -> ExecutionPlan:
        """
        Parse raw execution plan JSON into ExecutionPlan model.
        
        Args:
            raw_plan: Raw plan dictionary from PostgreSQL
            query: Original SQL query
            
        Returns:
            ExecutionPlan instance
        """
        # Extract plan data
        plan_data = raw_plan.get('Plan', {})
        
        # Create execution plan
        execution_plan = ExecutionPlan(
            plan_id=str(uuid.uuid4()),
            query=query,
            raw_json=raw_plan
        )
        
        # Extract timing information
        execution_plan.execution_time = raw_plan.get('Execution Time')
        execution_plan.planning_time = raw_plan.get('Planning Time')
        
        # Parse root node and build tree
        execution_plan.root_node = self._parse_node(plan_data)
        
        # Calculate total cost
        if execution_plan.root_node:
            execution_plan.total_cost = execution_plan.root_node.total_cost
        
        return execution_plan
    
    def _parse_node(self, node_data: Dict[str, Any], parent: Optional[PlanNode] = None) -> PlanNode:
        """
        Recursively parse execution plan node.
        
        Args:
            node_data: Node data dictionary
            parent: Parent node (if any)
            
        Returns:
            PlanNode instance
        """
        # Create plan node
        node = PlanNode(
            node_type=node_data.get('Node Type', 'Unknown'),
            node_id=str(uuid.uuid4()),
            parent=parent
        )
        
        # Extract cost metrics
        node.startup_cost = node_data.get('Startup Cost', 0.0)
        node.total_cost = node_data.get('Total Cost', 0.0)
        node.plan_rows = node_data.get('Plan Rows', 0)
        node.plan_width = node_data.get('Plan Width', 0)
        
        # Extract actual execution metrics (from EXPLAIN ANALYZE)
        if 'Actual Startup Time' in node_data:
            node.actual_time_first = node_data.get('Actual Startup Time')
            node.actual_time_last = node_data.get('Actual Total Time')
            node.actual_rows = node_data.get('Actual Rows')
            node.actual_loops = node_data.get('Actual Loops', 1)
        
        # Extract node details
        node.relation_name = node_data.get('Relation Name')
        node.alias = node_data.get('Alias')
        node.index_name = node_data.get('Index Name')
        node.filter = node_data.get('Filter')
        node.join_type = node_data.get('Join Type')
        
        # Extract output columns
        node.output = node_data.get('Output', [])
        
        # Store additional info
        for key, value in node_data.items():
            if key not in ['Node Type', 'Startup Cost', 'Total Cost', 'Plan Rows', 
                          'Plan Width', 'Actual Startup Time', 'Actual Total Time',
                          'Actual Rows', 'Actual Loops', 'Relation Name', 'Alias',
                          'Index Name', 'Filter', 'Join Type', 'Output', 'Plans']:
                node.extra_info[key] = value
        
        # Parse child nodes
        if 'Plans' in node_data:
            for child_data in node_data['Plans']:
                child_node = self._parse_node(child_data, parent=node)
                node.children.append(child_node)
        
        return node
    
    def compare_plans(self, plan1: ExecutionPlan, plan2: ExecutionPlan) -> Dict[str, Any]:
        """
        Compare two execution plans.
        
        Args:
            plan1: First execution plan
            plan2: Second execution plan
            
        Returns:
            Comparison dictionary
        """
        comparison = {
            'cost_difference': plan2.total_cost - plan1.total_cost,
            'cost_percentage': ((plan2.total_cost - plan1.total_cost) / plan1.total_cost * 100) if plan1.total_cost > 0 else 0,
            'improvement': plan1.total_cost > plan2.total_cost
        }
        
        # Compare execution times if available
        if plan1.execution_time and plan2.execution_time:
            comparison['time_difference'] = plan2.execution_time - plan1.execution_time
            comparison['time_percentage'] = ((plan2.execution_time - plan1.execution_time) / plan1.execution_time * 100) if plan1.execution_time > 0 else 0
        
        # Compare node counts
        comparison['nodes_plan1'] = len(plan1.get_all_nodes())
        comparison['nodes_plan2'] = len(plan2.get_all_nodes())
        
        # Compare sequential scans
        comparison['seq_scans_plan1'] = len(plan1.get_sequential_scans())
        comparison['seq_scans_plan2'] = len(plan2.get_sequential_scans())
        
        return comparison
