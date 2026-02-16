"""
Anti-Pattern Detector Service - Detects common query anti-patterns
"""

from typing import List
import re
from src.models.query_model import QueryModel
from src.models.plan_model import ExecutionPlan, PlanNode
from src.models.optimization_model import AntiPattern, Severity
from src.data_access.db_connector import DatabaseConnector
from src.utils.logger import get_logger

logger = get_logger(__name__)


class AntiPatternDetector:
    """
    Service for detecting SQL query anti-patterns.
    """
    
    def __init__(self, db_connector: DatabaseConnector):
        """
        Initialize anti-pattern detector.
        
        Args:
            db_connector: Database connector instance
        """
        self.db_connector = db_connector
        logger.info("Anti-pattern detector initialized")
    
    def detect(self, query_model: QueryModel, execution_plan: ExecutionPlan) -> List[AntiPattern]:
        """
        Detect anti-patterns in query and execution plan.
        
        Args:
            query_model: Parsed query model
            execution_plan: Execution plan
            
        Returns:
            List of detected anti-patterns
        """
        logger.info("Detecting anti-patterns")
        
        anti_patterns = []
        
        # Check SELECT *
        anti_patterns.extend(self._check_select_star(query_model))
        
        # Check missing WHERE clause
        anti_patterns.extend(self._check_missing_where(query_model))
        
        # Check Cartesian joins
        anti_patterns.extend(self._check_cartesian_joins(query_model, execution_plan))
        
        # Check functions in WHERE
        anti_patterns.extend(self._check_functions_in_where(query_model))
        
        # Check excessive subqueries
        anti_patterns.extend(self._check_excessive_subqueries(query_model))
        
        # Check sequential scans on large tables
        anti_patterns.extend(self._check_sequential_scans(execution_plan))
        
        # Check OR conditions preventing index use
        anti_patterns.extend(self._check_or_conditions(query_model))
        
        # Check LIKE with leading wildcard
        anti_patterns.extend(self._check_leading_wildcard(query_model))
        
        logger.info(f"Detected {len(anti_patterns)} anti-patterns")
        return anti_patterns
    
    def _check_select_star(self, query_model: QueryModel) -> List[AntiPattern]:
        """Check for SELECT * usage"""
        anti_patterns = []
        
        if 'SELECT *' in query_model.raw_query.upper():
            anti_patterns.append(AntiPattern(
                pattern_type="SELECT_STAR",
                severity=Severity.MEDIUM,
                title="Using SELECT *",
                description="Selecting all columns with SELECT * is inefficient and can cause issues.",
                affected_code="SELECT *",
                performance_impact="Fetches unnecessary data, increases I/O and network traffic",
                estimated_impact="May transfer 2-10x more data than needed",
                recommendation="Specify only the columns you need",
                fix_example="SELECT id, name, email FROM users"
            ))
        
        return anti_patterns
    
    def _check_missing_where(self, query_model: QueryModel) -> List[AntiPattern]:
        """Check for missing WHERE clause"""
        anti_patterns = []
        
        query_upper = query_model.raw_query.upper()
        
        # Check if it's a SELECT with tables but no WHERE
        if 'SELECT' in query_upper and 'FROM' in query_upper:
            if 'WHERE' not in query_upper and 'JOIN' not in query_upper:
                # Check if tables are potentially large
                for table in query_model.tables:
                    try:
                        stats = self.db_connector.get_table_stats(table)
                        if stats and stats.get('row_count', 0) > 10000:
                            anti_patterns.append(AntiPattern(
                                pattern_type="MISSING_WHERE",
                                severity=Severity.HIGH,
                                title="Missing WHERE clause on large table",
                                description=f"Query on table '{table}' lacks WHERE clause and may return many rows.",
                                affected_code=f"FROM {table}",
                                performance_impact="Full table scan, returns all rows",
                                estimated_impact=f"May return {stats.get('row_count', 0):,} rows",
                                recommendation="Add a WHERE clause to filter results",
                                fix_example=f"SELECT ... FROM {table} WHERE condition"
                            ))
                    except Exception as e:
                        logger.debug(f"Could not get stats for table {table}: {e}")
        
        return anti_patterns
    
    def _check_cartesian_joins(self, query_model: QueryModel, execution_plan: ExecutionPlan) -> List[AntiPattern]:
        """Check for Cartesian joins (cross joins)"""
        anti_patterns = []
        
        # Check if we have multiple tables but no joins
        if len(query_model.tables) > 1 and len(query_model.joins) == 0:
            # Check for comma-separated tables (implicit cross join)
            if ',' in query_model.raw_query:
                anti_patterns.append(AntiPattern(
                    pattern_type="CARTESIAN_JOIN",
                    severity=Severity.CRITICAL,
                    title="Potential Cartesian Join",
                    description="Multiple tables without explicit JOIN conditions may result in a Cartesian product.",
                    affected_code="Multiple tables without JOIN",
                    performance_impact="Exponential row multiplication",
                    estimated_impact="Rows = product of all table row counts",
                    recommendation="Use explicit JOIN with ON conditions",
                    fix_example="FROM table1 JOIN table2 ON table1.id = table2.id"
                ))
        
        # Check execution plan for Nested Loop without join filter
        for node in execution_plan.get_all_nodes():
            if node.node_type == "Nested Loop" and not node.join_type and not node.filter:
                anti_patterns.append(AntiPattern(
                    pattern_type="CARTESIAN_JOIN",
                    severity=Severity.CRITICAL,
                    title="Cartesian Join Detected in Plan",
                    description="Execution plan shows a Nested Loop without join conditions.",
                    affected_code="Nested Loop operation",
                    performance_impact="Every row from one table is joined with every row from another",
                    recommendation="Add proper JOIN conditions",
                    fix_example="JOIN ... ON table1.key = table2.key"
                ))
                break
        
        return anti_patterns
    
    def _check_functions_in_where(self, query_model: QueryModel) -> List[AntiPattern]:
        """Check for functions applied to indexed columns in WHERE"""
        anti_patterns = []
        
        for clause in query_model.where_clauses:
            # Check for function calls on left side of comparison
            # Pattern: FUNCTION(column) = value
            func_pattern = r'(\w+)\s*\(\s*(\w+)\s*\)\s*[=<>!]'
            matches = re.findall(func_pattern, clause, re.IGNORECASE)
            
            if matches:
                for func_name, column_name in matches:
                    anti_patterns.append(AntiPattern(
                        pattern_type="FUNCTION_IN_WHERE",
                        severity=Severity.HIGH,
                        title="Function on indexed column in WHERE",
                        description=f"Using function {func_name}() on column '{column_name}' prevents index usage.",
                        affected_code=f"{func_name}({column_name})",
                        performance_impact="Forces full table scan, cannot use index",
                        recommendation="Apply function to comparison value instead, or use function-based index",
                        fix_example=f"WHERE {column_name} = REVERSE_FUNCTION(value)"
                    ))
        
        return anti_patterns
    
    def _check_excessive_subqueries(self, query_model: QueryModel) -> List[AntiPattern]:
        """Check for excessive nested subqueries"""
        anti_patterns = []
        
        # Count SELECT statements (excluding the main one)
        subquery_count = query_model.raw_query.upper().count('SELECT') - 1
        
        if subquery_count > 3:
            anti_patterns.append(AntiPattern(
                pattern_type="EXCESSIVE_SUBQUERIES",
                severity=Severity.MEDIUM,
                title="Excessive nested subqueries",
                description=f"Query contains {subquery_count} subqueries, which may be hard to optimize.",
                affected_code=f"{subquery_count} nested SELECT statements",
                performance_impact="Complex execution plan, difficult to optimize",
                recommendation="Consider rewriting with JOINs or CTEs (WITH clause)",
                fix_example="WITH subquery AS (...) SELECT ... FROM subquery"
            ))
        
        return anti_patterns
    
    def _check_sequential_scans(self, execution_plan: ExecutionPlan) -> List[AntiPattern]:
        """Check for sequential scans on large tables"""
        anti_patterns = []
        
        seq_scans = execution_plan.get_sequential_scans()
        
        for node in seq_scans:
            # Check if scanning many rows
            if node.plan_rows > 10000:
                table_name = node.relation_name or "unknown"
                
                anti_patterns.append(AntiPattern(
                    pattern_type="SEQUENTIAL_SCAN",
                    severity=Severity.HIGH if node.plan_rows > 100000 else Severity.MEDIUM,
                    title=f"Sequential scan on large table",
                    description=f"Sequential scan on table '{table_name}' ({node.plan_rows:,} estimated rows).",
                    affected_code=f"Seq Scan on {table_name}",
                    performance_impact="Reads entire table from disk",
                    estimated_impact=f"Scanning {node.plan_rows:,} rows",
                    recommendation="Consider adding an index on filtered/joined columns",
                    fix_example=f"CREATE INDEX idx_{table_name}_column ON {table_name}(column)"
                ))
        
        return anti_patterns
    
    def _check_or_conditions(self, query_model: QueryModel) -> List[AntiPattern]:
        """Check for OR conditions that may prevent index usage"""
        anti_patterns = []
        
        for clause in query_model.where_clauses:
            if ' OR ' in clause.upper():
                # OR conditions can prevent index usage in some cases
                anti_patterns.append(AntiPattern(
                    pattern_type="OR_CONDITION",
                    severity=Severity.LOW,
                    title="OR condition in WHERE clause",
                    description="OR conditions may prevent efficient index usage in some cases.",
                    affected_code=clause,
                    performance_impact="May prevent index optimization",
                    recommendation="Consider using IN clause or UNION instead",
                    fix_example="WHERE column IN (value1, value2) or use UNION"
                ))
        
        return anti_patterns
    
    def _check_leading_wildcard(self, query_model: QueryModel) -> List[AntiPattern]:
        """Check for LIKE with leading wildcard"""
        anti_patterns = []
        
        # Pattern: LIKE '%something'
        like_pattern = r"LIKE\s+['\"]%"
        
        if re.search(like_pattern, query_model.raw_query, re.IGNORECASE):
            anti_patterns.append(AntiPattern(
                pattern_type="LEADING_WILDCARD",
                severity=Severity.MEDIUM,
                title="LIKE with leading wildcard",
                description="Using LIKE '%pattern' prevents index usage.",
                affected_code="LIKE '%...'",
                performance_impact="Cannot use index, requires full scan",
                recommendation="If possible, avoid leading wildcard or use full-text search",
                fix_example="WHERE column LIKE 'pattern%' or use full-text search"
            ))
        
        return anti_patterns
