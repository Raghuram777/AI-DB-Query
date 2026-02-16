"""
Optimizer Service - Generates optimization recommendations
"""

from typing import List
from src.models.query_model import QueryModel
from src.models.plan_model import ExecutionPlan, PlanNode
from src.models.optimization_model import (
    OptimizationResult, IndexRecommendation, QueryRewrite, 
    AntiPattern, Severity
)
from src.data_access.db_connector import DatabaseConnector
from src.utils.logger import get_logger

logger = get_logger(__name__)


class OptimizerService:
    """
    Service for generating query optimization recommendations.
    """
    
    def __init__(self, db_connector: DatabaseConnector):
        """
        Initialize optimizer service.
        
        Args:
            db_connector: Database connector instance
        """
        self.db_connector = db_connector
        logger.info("Optimizer service initialized")
    
    def optimize(
        self,
        query_model: QueryModel,
        execution_plan: ExecutionPlan,
        anti_patterns: List[AntiPattern]
    ) -> OptimizationResult:
        """
        Generate comprehensive optimization recommendations.
        
        Args:
            query_model: Parsed query model
            execution_plan: Execution plan
            anti_patterns: Detected anti-patterns
            
        Returns:
            OptimizationResult with all recommendations
        """
        logger.info("Generating optimization recommendations")
        
        result = OptimizationResult(
            original_query=query_model.raw_query,
            anti_patterns=anti_patterns
        )
        
        # Generate index recommendations
        result.index_recommendations = self._recommend_indexes(query_model, execution_plan)
        
        # Generate query rewrites
        result.query_rewrites = self._recommend_rewrites(query_model, anti_patterns)
        
        # Generate general recommendations
        result.general_recommendations = self._general_recommendations(query_model, execution_plan)
        
        # Calculate summary
        result.calculate_summary()
        
        logger.info(f"Generated {len(result.index_recommendations)} index recommendations and "
                   f"{len(result.query_rewrites)} query rewrites")
        
        return result
    
    def _recommend_indexes(self, query_model: QueryModel, execution_plan: ExecutionPlan) -> List[IndexRecommendation]:
        """
        Recommend indexes based on query and execution plan.
        
        Args:
            query_model: Parsed query model
            execution_plan: Execution plan
            
        Returns:
            List of index recommendations
        """
        recommendations = []
        
        # Check for sequential scans
        seq_scans = execution_plan.get_sequential_scans()
        
        for node in seq_scans:
            if node.plan_rows > 1000 and node.relation_name:
                table_name = node.relation_name
                
                # Check if table already has indexes
                existing_indexes = self.db_connector.get_indexes(table_name)
                
                # Extract columns from filter
                columns = self._extract_filter_columns(node.filter) if node.filter else []
                
                # Extract columns from WHERE clauses
                for clause in query_model.where_clauses:
                    cols = self._extract_columns_from_condition(clause, table_name)
                    columns.extend(cols)
                
                # Remove duplicates
                columns = list(set(columns))
                
                if columns:
                    for column in columns:
                        # Check if index already exists
                        index_exists = any(column in idx.get('index_definition', '') 
                                         for idx in existing_indexes)
                        
                        if not index_exists:
                            ddl = f"CREATE INDEX idx_{table_name}_{column} ON {table_name}({column});"
                            
                            recommendations.append(IndexRecommendation(
                                table_name=table_name,
                                columns=[column],
                                index_type="btree",
                                reason=f"Sequential scan on {node.plan_rows:,} rows",
                                expected_benefit="Should enable index scan instead of sequential scan",
                                estimated_performance_gain="50-90% faster for filtered queries",
                                estimated_storage_cost="~5-10% of table size",
                                estimated_write_overhead="5-10% slower inserts/updates",
                                create_index_ddl=ddl,
                                priority=Severity.HIGH if node.plan_rows > 100000 else Severity.MEDIUM
                            ))
        
        # Check for join columns
        for join in query_model.joins:
            table_name = join['table']
            condition = join['condition']
            
            # Extract columns from join condition
            columns = self._extract_columns_from_condition(condition, table_name)
            
            for column in columns:
                existing_indexes = self.db_connector.get_indexes(table_name)
                index_exists = any(column in idx.get('index_definition', '') 
                                 for idx in existing_indexes)
                
                if not index_exists:
                    ddl = f"CREATE INDEX idx_{table_name}_{column} ON {table_name}({column});"
                    
                    recommendations.append(IndexRecommendation(
                        table_name=table_name,
                        columns=[column],
                        index_type="btree",
                        reason=f"Join column for {join['type']} JOIN",
                        expected_benefit="Faster join execution",
                        estimated_performance_gain="30-70% faster joins",
                        create_index_ddl=ddl,
                        priority=Severity.MEDIUM
                    ))
        
        return recommendations
    
    def _recommend_rewrites(self, query_model: QueryModel, anti_patterns: List[AntiPattern]) -> List[QueryRewrite]:
        """
        Recommend query rewrites based on anti-patterns.
        
        Args:
            query_model: Parsed query model
            anti_patterns: Detected anti-patterns
            
        Returns:
            List of query rewrites
        """
        rewrites = []
        
        for anti_pattern in anti_patterns:
            if anti_pattern.pattern_type == "SELECT_STAR":
                # Suggest specifying columns
                if query_model.tables:
                    table = query_model.tables[0]
                    try:
                        columns_info = self.db_connector.get_table_info(table)
                        column_names = [col['column_name'] for col in columns_info[:5]]  # First 5 columns
                        
                        if column_names:
                            rewritten = query_model.raw_query.replace(
                                "SELECT *",
                                f"SELECT {', '.join(column_names)}"
                            )
                            
                            rewrites.append(QueryRewrite(
                                original_query=query_model.raw_query,
                                rewritten_query=rewritten,
                                reason="Replace SELECT * with specific columns",
                                optimization_type="Column Selection",
                                expected_improvement="Reduced data transfer and I/O",
                                estimated_speedup="10-50% faster depending on table width",
                                explanation="Only fetching necessary columns reduces memory and network overhead"
                            ))
                    except Exception as e:
                        logger.debug(f"Could not get columns for {table}: {e}")
            
            elif anti_pattern.pattern_type == "EXCESSIVE_SUBQUERIES":
                # Suggest using CTE
                rewritten_hint = query_model.raw_query[:200] + "\n\n-- Suggested: Rewrite using CTEs (WITH clause)"
                
                rewrites.append(QueryRewrite(
                    original_query=query_model.raw_query,
                    rewritten_query=rewritten_hint,
                    reason="Excessive subqueries can be hard to optimize",
                    optimization_type="Query Structure",
                    expected_improvement="Better query plan, more readable",
                    explanation="CTEs (Common Table Expressions) are more readable and can be optimized better",
                    trade_offs=["Requires PostgreSQL 12+ for best optimization"]
                ))
            
            elif anti_pattern.pattern_type == "OR_CONDITION":
                # Suggest UNION or IN
                rewrites.append(QueryRewrite(
                    original_query=query_model.raw_query,
                    rewritten_query="-- Consider using IN clause or UNION instead of OR",
                    reason="OR conditions may prevent index usage",
                    optimization_type="Predicate Optimization",
                    expected_improvement="Better index utilization",
                    explanation="IN clause or UNION can sometimes be optimized better than OR"
                ))
        
        return rewrites
    
    def _general_recommendations(self, query_model: QueryModel, execution_plan: ExecutionPlan) -> List[str]:
        """
        Generate general optimization recommendations.
        
        Args:
            query_model: Parsed query model
            execution_plan: Execution plan
            
        Returns:
            List of recommendation strings
        """
        recommendations = []
        
        # Check query complexity
        all_nodes = execution_plan.get_all_nodes()
        
        if len(all_nodes) > 15:
            recommendations.append(
                "Query has a complex execution plan with many operations. "
                "Consider breaking it into simpler queries."
            )
        
        # Check for sorts
        sort_nodes = [n for n in all_nodes if n.node_type == "Sort"]
        if len(sort_nodes) > 2:
            recommendations.append(
                "Multiple sort operations detected. Consider adding indexes to avoid sorting."
            )
        
        # Check for hash joins on large datasets
        hash_joins = [n for n in all_nodes if n.node_type == "Hash Join"]
        for node in hash_joins:
            if node.plan_rows > 100000:
                recommendations.append(
                    f"Large hash join operation ({node.plan_rows:,} rows). "
                    "Ensure sufficient work_mem is configured."
                )
        
        # Check execution time vs planning time
        if execution_plan.execution_time and execution_plan.planning_time:
            if execution_plan.planning_time > execution_plan.execution_time * 0.1:
                recommendations.append(
                    "Planning time is significant. Consider using prepared statements for repeated queries."
                )
        
        # Check for materialization opportunities
        if len(query_model.tables) > 3:
            recommendations.append(
                "Query involves multiple tables. If this query runs frequently, "
                "consider creating a materialized view."
            )
        
        return recommendations
    
    def _extract_filter_columns(self, filter_str: str) -> List[str]:
        """
        Extract column names from filter string.
        
        Args:
            filter_str: Filter condition string
            
        Returns:
            List of column names
        """
        import re
        
        # Simple pattern to extract identifiers before operators
        pattern = r'([a-zA-Z_][a-zA-Z0-9_]*)\s*[=<>!]'
        matches = re.findall(pattern, filter_str)
        
        return matches
    
    def _extract_columns_from_condition(self, condition: str, table_name: str) -> List[str]:
        """
        Extract columns from a condition that belong to specified table.
        
        Args:
            condition: SQL condition string
            table_name: Table to extract columns for
            
        Returns:
            List of column names
        """
        import re
        
        columns = []
        
        # Pattern: table.column or column
        pattern = rf'(?:{table_name}\.)?([a-zA-Z_][a-zA-Z0-9_]*)'
        matches = re.findall(pattern, condition)
        
        # Filter out SQL keywords
        keywords = {'AND', 'OR', 'NOT', 'IN', 'BETWEEN', 'LIKE', 'IS', 'NULL'}
        columns = [m for m in matches if m.upper() not in keywords]
        
        return columns
