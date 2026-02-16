"""
Learning Service - Provides educational content and beginner-friendly explanations
"""

from typing import Dict, List, Any
from src.models.plan_model import ExecutionPlan, PlanNode
from src.utils.logger import get_logger

logger = get_logger(__name__)


class LearningService:
    """
    Service for providing educational content about query optimization.
    """
    
    # Glossary of database terms
    GLOSSARY = {
        'Sequential Scan': {
            'simple': "Reading every row in a table from start to finish",
            'detailed': "A Sequential Scan reads through all rows in a table sequentially, checking each one against the query conditions. This is like reading a book page by page to find a specific sentence.",
            'when_used': "Used when no index is available or when most rows match the conditions",
            'performance': "Can be slow on large tables. Consider adding an index if you frequently filter on specific columns."
        },
        'Index Scan': {
            'simple': "Using an index to quickly jump to specific rows",
            'detailed': "An Index Scan uses a pre-built index structure (like a book's index) to quickly locate rows that match query conditions, avoiding the need to read every row.",
            'when_used': "Used when an index exists on the filtered/joined columns and only a small percentage of rows match",
            'performance': "Much faster than Sequential Scan for selective queries. Most efficient when returning <10% of table rows."
        },
        'Index Only Scan': {
            'simple': "Getting data directly from an index without touching the table",
            'detailed': "The most efficient type of scan where all required data is available in the index itself, eliminating the need to access the table at all.",
            'when_used': "Used when all SELECT columns and WHERE conditions are covered by a single index",
            'performance': "Fastest scan type. Consider covering indexes for frequently used query patterns."
        },
        'Nested Loop': {
            'simple': "Joining tables by checking each row in one table against all rows in another",
            'detailed': "For each row in the outer table, the database scans the inner table to find matching rows. Like nested for-loops in programming.",
            'when_used': "Efficient when the inner table is small or has an index on the join column",
            'performance': "Can be slow if both tables are large without indexes. O(N*M) complexity."
        },
        'Hash Join': {
            'simple': "Building a hash table from one table to quickly find matches in another",
            'detailed': "Creates a hash table from the smaller table, then probes it for each row in the larger table. Very efficient for equality joins.",
            'when_used': "Used for large tables with equality join conditions (=)",
            'performance': "Very efficient for large joins. Requires memory for hash table (configured by work_mem)."
        },
        'Merge Join': {
            'simple': "Joining two already-sorted tables by merging them together",
            'detailed': "Combines two sorted inputs by advancing through both simultaneously. Like merging two sorted lists.",
            'when_used': "Used when both inputs are already sorted (or can be sorted efficiently)",
            'performance': "Efficient for large joins when data is already sorted. O(N+M) complexity."
        },
        'Hash': {
            'simple': "Creating a temporary hash table for joining",
            'detailed': "Builds a hash table in memory from one side of a join operation, used by Hash Join.",
            'when_used': "Part of Hash Join operation",
            'performance': "Memory usage depends on table size and work_mem setting."
        },
        'Sort': {
            'simple': "Sorting rows by one or more columns",
            'detailed': "Orders rows according to ORDER BY clause or to prepare for Merge Join.",
            'when_used': "Required by ORDER BY, GROUP BY, or Merge Join operations",
            'performance': "Can be expensive for large datasets. Consider indexes to avoid sorting."
        },
        'Aggregate': {
            'simple': "Calculating summary values like COUNT, SUM, AVG",
            'detailed': "Performs aggregation operations (COUNT, SUM, MAX, MIN, AVG) on grouped rows.",
            'when_used': "Used with aggregate functions and GROUP BY clauses",
            'performance': "Performance depends on whether data needs sorting first."
        },
        'Limit': {
            'simple': "Stopping after returning a specific number of rows",
            'detailed': "Limits the number of rows returned by the query. Stops execution once enough rows are produced.",
            'when_used': "Used with LIMIT clause",
            'performance': "Very efficient - stops processing as soon as limit is reached."
        },
        'Bitmap Heap Scan': {
            'simple': "Using multiple indexes together to find rows",
            'detailed': "Combines multiple bitmap index scans, then fetches matching rows from the table in physical order.",
            'when_used': "Used when multiple indexes can be combined (AND/OR conditions)",
            'performance': "Efficient for conditions that match moderate number of rows."
        },
        'Bitmap Index Scan': {
            'simple': "Creating a bitmap of row locations from an index",
            'detailed': "Scans an index and creates a bitmap of matching row locations, later used by Bitmap Heap Scan.",
            'when_used': "Part of Bitmap Heap Scan operation",
            'performance': "Efficient way to combine multiple indexes."
        }
    }
    
    def __init__(self):
        """Initialize learning service"""
        logger.info("Learning service initialized")
    
    def explain_concept(self, concept: str, detail_level: str = 'simple') -> str:
        """
        Explain a database concept.
        
        Args:
            concept: Concept name (e.g., "Sequential Scan")
            detail_level: 'simple' or 'detailed'
            
        Returns:
            Explanation text
        """
        if concept in self.GLOSSARY:
            entry = self.GLOSSARY[concept]
            if detail_level == 'detailed':
                return entry['detailed']
            return entry['simple']
        
        return f"No explanation available for '{concept}'"
    
    def get_glossary_entry(self, term: str) -> Dict[str, str]:
        """
        Get complete glossary entry for a term.
        
        Args:
            term: Database term
            
        Returns:
            Dictionary with all information about the term
        """
        return self.GLOSSARY.get(term, {
            'simple': 'Term not found in glossary',
            'detailed': 'Term not found in glossary',
            'when_used': 'N/A',
            'performance': 'N/A'
        })
    
    def generate_learning_tips(self, execution_plan: ExecutionPlan) -> List[str]:
        """
        Generate learning tips based on execution plan.
        
        Args:
            execution_plan: Execution plan to analyze
            
        Returns:
            List of learning tips
        """
        tips = []
        all_nodes = execution_plan.get_all_nodes()
        
        # Tip about scans
        seq_scans = execution_plan.get_sequential_scans()
        if seq_scans:
            tips.append(
                "💡 **Sequential Scans**: Your query is reading entire table(s). "
                "This is fine for small tables, but consider adding indexes for large tables "
                "to make queries faster."
            )
        
        # Tip about indexes
        index_scans = [n for n in all_nodes if n.is_index_scan()]
        if index_scans:
            tips.append(
                "✅ **Index Usage**: Your query is using indexes, which is great! "
                "Indexes help the database find data quickly without reading the entire table."
            )
        
        # Tip about joins
        joins = [n for n in all_nodes if 'Join' in n.node_type]
        if joins:
            join_types = set(n.node_type for n in joins)
            tips.append(
                f"🔗 **Joins**: Your query uses {', '.join(join_types)}. "
                "Different join algorithms are chosen by the database based on data size and indexes. "
                "Hash Joins are common for large tables, Nested Loops for small tables with indexes."
            )
        
        # Tip about sorting
        sorts = [n for n in all_nodes if n.node_type == 'Sort']
        if sorts:
            tips.append(
                "📊 **Sorting**: Your query requires sorting data. "
                "Sorting can be expensive for large datasets. "
                "If you ORDER BY frequently on the same column(s), consider adding an index."
            )
        
        # Tip about query cost
        if execution_plan.total_cost < 100:
            tips.append(
                "✨ **Performance**: Your query has a low cost, which means it should execute quickly. "
                "Well done!"
            )
        elif execution_plan.total_cost > 10000:
            tips.append(
                "⚠️ **Performance**: Your query has a high cost. "
                "This might be normal for complex queries on large datasets, "
                "but consider optimization if it's running slowly."
            )
        
        return tips
    
    def generate_step_by_step(self, execution_plan: ExecutionPlan) -> List[Dict[str, Any]]:
        """
        Generate step-by-step execution walkthrough.
        
        Args:
            execution_plan: Execution plan
            
        Returns:
            List of steps with explanations
        """
        if not execution_plan.root_node:
            return []
        
        steps = []
        
        def traverse(node: PlanNode, step_num: int, parent_desc: str = "") -> int:
            """Traverse tree and create steps (leaf to root order)"""
            
            # Process children first (bottom-up execution)
            for child in node.children:
                step_num = traverse(child, step_num, f"for {node.node_type}")
            
            # Create step for this node
            step = {
                'number': step_num,
                'operation': node.node_type,
                'description': self._create_step_description(node, parent_desc),
                'simple_explanation': self.explain_concept(node.node_type, 'simple'),
                'details': {
                    'cost': node.total_cost,
                    'rows': node.plan_rows,
                    'relation': node.relation_name,
                    'index': node.index_name,
                    'filter': node.filter
                }
            }
            
            steps.append(step)
            return step_num + 1
        
        traverse(execution_plan.root_node, 1)
        return steps
    
    def _create_step_description(self, node: PlanNode, parent_desc: str) -> str:
        """Create description for a step"""
        desc = f"**{node.node_type}**"
        
        if node.relation_name:
            desc += f" on table `{node.relation_name}`"
        
        if node.index_name:
            desc += f" using index `{node.index_name}`"
        
        if node.filter:
            desc += f"\n  - Filter: `{node.filter[:100]}`"
        
        if parent_desc:
            desc += f"\n  - Purpose: {parent_desc}"
        
        return desc
    
    def generate_quiz_question(self, execution_plan: ExecutionPlan) -> Dict[str, Any]:
        """
        Generate a quiz question based on the execution plan.
        
        Args:
            execution_plan: Execution plan
            
        Returns:
            Quiz question dictionary
        """
        # Simple quiz question about the plan
        seq_scans = execution_plan.get_sequential_scans()
        
        if seq_scans:
            return {
                'question': "What could make this query faster?",
                'options': [
                    "Add an index on the filtered columns",
                    "Remove the WHERE clause",
                    "Use SELECT * instead",
                    "Add more tables to the query"
                ],
                'correct_answer': 0,
                'explanation': "Adding an index on filtered columns can help the database avoid sequential scans and find rows faster."
            }
        
        return {
            'question': "What does the execution plan show?",
            'options': [
                "How the database will execute the query",
                "The query results",
                "Database connection info",
                "Table schema"
            ],
            'correct_answer': 0,
            'explanation': "An execution plan shows the steps the database will take to execute a query, helping you understand and optimize performance."
        }
    
    def get_all_concepts(self) -> List[str]:
        """Get list of all concepts in glossary"""
        return list(self.GLOSSARY.keys())
    
    def search_glossary(self, search_term: str) -> List[Dict[str, Any]]:
        """
        Search glossary for matching terms.
        
        Args:
            search_term: Search string
            
        Returns:
            List of matching glossary entries
        """
        results = []
        search_lower = search_term.lower()
        
        for term, entry in self.GLOSSARY.items():
            if (search_lower in term.lower() or 
                search_lower in entry['simple'].lower() or
                search_lower in entry['detailed'].lower()):
                results.append({
                    'term': term,
                    'entry': entry
                })
        
        return results
