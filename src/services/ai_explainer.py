"""
AI Explainer Service - Generates human-readable explanations of execution plans
"""

import os
from typing import Dict, Any, Optional, List
from src.models.plan_model import ExecutionPlan, PlanNode
from src.data_access.cache_manager import get_cache
from src.utils.logger import get_logger

logger = get_logger(__name__)


class AIExplainerService:
    """
    Service for generating AI-powered explanations of query execution plans.
    Uses a hybrid approach: rule-based for common patterns, LLM for complex cases.
    """
    
    def __init__(self, use_llm: bool = False, api_key: Optional[str] = None):
        """
        Initialize AI explainer service.
        
        Args:
            use_llm: Whether to use LLM API (OpenAI/Anthropic)
            api_key: API key for LLM service
        """
        self.use_llm = use_llm
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        self.cache = get_cache()
        
        # Initialize LLM client if needed
        self.llm_client = None
        if self.use_llm and self.api_key:
            try:
                import openai
                self.llm_client = openai.OpenAI(api_key=self.api_key)
                logger.info("AI explainer initialized with LLM support")
            except Exception as e:
                logger.warning(f"Failed to initialize LLM client: {e}. Using rule-based only.")
                self.use_llm = False
        else:
            logger.info("AI explainer initialized with rule-based explanations only")
    
    def explain_plan(self, execution_plan: ExecutionPlan, beginner_mode: bool = False) -> str:
        """
        Generate explanation for execution plan.
        
        Args:
            execution_plan: Execution plan to explain
            beginner_mode: If True, use simpler language
            
        Returns:
            Explanation string
        """
        logger.info(f"Generating explanation (beginner_mode={beginner_mode})")
        
        # Check cache
        cache_key = f"explain_{'beginner' if beginner_mode else 'advanced'}"
        cached = self.cache.get(execution_plan.query, prefix=cache_key)
        if cached:
            return cached
        
        # Generate explanation
        if self.use_llm and self.llm_client:
            explanation = self._llm_explain(execution_plan, beginner_mode)
        else:
            explanation = self._rule_based_explain(execution_plan, beginner_mode)
        
        # Cache result
        self.cache.set(execution_plan.query, explanation, prefix=cache_key)
        
        return explanation
    
    def _rule_based_explain(self, execution_plan: ExecutionPlan, beginner_mode: bool) -> str:
        """
        Generate explanation using rule-based approach.
        
        Args:
            execution_plan: Execution plan
            beginner_mode: If True, use simpler language
            
        Returns:
            Explanation string
        """
        parts = []
        
        # Overview
        parts.append(self._generate_overview(execution_plan, beginner_mode))
        parts.append("")
        
        # Execution flow
        parts.append(self._generate_execution_flow(execution_plan, beginner_mode))
        parts.append("")
        
        # Key operations
        parts.append(self._explain_key_operations(execution_plan, beginner_mode))
        parts.append("")
        
        # Performance insights
        parts.append(self._generate_performance_insights(execution_plan, beginner_mode))
        
        return "\n".join(parts)
    
    def _generate_overview(self, execution_plan: ExecutionPlan, beginner_mode: bool) -> str:
        """Generate overview of the execution plan"""
        if beginner_mode:
            overview = "📊 **Query Execution Overview**\n\n"
            overview += f"This query will be executed in {len(execution_plan.get_all_nodes())} steps. "
            
            if execution_plan.total_cost < 100:
                overview += "The estimated cost is **low** ✅, so this should be fast."
            elif execution_plan.total_cost < 1000:
                overview += "The estimated cost is **moderate** ⚠️."
            else:
                overview += "The estimated cost is **high** 🔴, which means it might be slow."
            
            if execution_plan.execution_time:
                overview += f"\n\nActual execution time: **{execution_plan.execution_time:.2f} ms**"
        else:
            overview = "**Execution Plan Analysis**\n\n"
            overview += f"- Total Cost: {execution_plan.total_cost:.2f}\n"
            overview += f"- Plan Nodes: {len(execution_plan.get_all_nodes())}\n"
            
            if execution_plan.execution_time:
                overview += f"- Execution Time: {execution_plan.execution_time:.2f} ms\n"
            if execution_plan.planning_time:
                overview += f"- Planning Time: {execution_plan.planning_time:.2f} ms\n"
        
        return overview
    
    def _generate_execution_flow(self, execution_plan: ExecutionPlan, beginner_mode: bool) -> str:
        """Generate execution flow description"""
        if not execution_plan.root_node:
            return ""
        
        if beginner_mode:
            flow = "🔄 **How Your Query Will Execute**\n\n"
            flow += "The database will process your query in these steps (from bottom to top):\n\n"
        else:
            flow = "**Execution Flow**\n\n"
        
        # Get execution order (leaf to root)
        nodes = self._get_execution_order(execution_plan.root_node)
        
        for i, node in enumerate(nodes, 1):
            flow += f"{i}. {self._explain_node(node, beginner_mode)}\n"
        
        return flow
    
    def _explain_key_operations(self, execution_plan: ExecutionPlan, beginner_mode: bool) -> str:
        """Explain key operations in the plan"""
        if beginner_mode:
            key_ops = "🔑 **Important Operations**\n\n"
        else:
            key_ops = "**Key Operations**\n\n"
        
        all_nodes = execution_plan.get_all_nodes()
        
        # Find interesting operations
        scans = [n for n in all_nodes if 'Scan' in n.node_type]
        joins = [n for n in all_nodes if 'Join' in n.node_type]
        expensive = execution_plan.get_expensive_nodes(threshold=100)
        
        if scans:
            if beginner_mode:
                key_ops += "**Table Scans:**\n"
                for scan in scans:
                    table = scan.relation_name or "table"
                    if scan.is_sequential_scan():
                        key_ops += f"- Reading ALL rows from {table} ⚠️\n"
                    else:
                        key_ops += f"- Using an index to quickly find rows in {table} ✅\n"
            else:
                key_ops += "**Scan Operations:**\n"
                for scan in scans:
                    key_ops += f"- {scan.node_type} on {scan.relation_name or 'table'} "
                    key_ops += f"(cost: {scan.total_cost:.2f}, rows: {scan.plan_rows})\n"
            key_ops += "\n"
        
        if joins:
            if beginner_mode:
                key_ops += "**Joining Tables:**\n"
                for join in joins:
                    key_ops += f"- Combining data using {join.node_type}\n"
            else:
                key_ops += "**Join Operations:**\n"
                for join in joins:
                    key_ops += f"- {join.node_type} (cost: {join.total_cost:.2f})\n"
            key_ops += "\n"
        
        if expensive:
            if beginner_mode:
                key_ops += "**⚠️ Most Expensive Operations:**\n"
                for node in expensive[:3]:
                    key_ops += f"- {node.node_type} is taking a lot of resources\n"
            else:
                key_ops += "**Expensive Operations:**\n"
                for node in expensive[:3]:
                    key_ops += f"- {node.node_type} (cost: {node.total_cost:.2f})\n"
        
        return key_ops
    
    def _generate_performance_insights(self, execution_plan: ExecutionPlan, beginner_mode: bool) -> str:
        """Generate performance insights"""
        if beginner_mode:
            insights = "💡 **Performance Tips**\n\n"
        else:
            insights = "**Performance Insights**\n\n"
        
        seq_scans = execution_plan.get_sequential_scans()
        expensive = execution_plan.get_expensive_nodes()
        
        if seq_scans:
            if beginner_mode:
                insights += f"- Your query is reading {len(seq_scans)} table(s) completely. "
                insights += "Adding indexes could make it much faster! 🚀\n"
            else:
                insights += f"- {len(seq_scans)} sequential scan(s) detected. Consider adding indexes.\n"
        
        if len(expensive) > 2:
            if beginner_mode:
                insights += "- Several operations are expensive. This query might benefit from optimization.\n"
            else:
                insights += f"- {len(expensive)} high-cost operations. Review query structure and indexing strategy.\n"
        
        if execution_plan.total_cost < 100:
            if beginner_mode:
                insights += "- Overall, this query looks efficient! ✅\n"
            else:
                insights += "- Query cost is acceptable for most use cases.\n"
        
        return insights
    
    def _explain_node(self, node: PlanNode, beginner_mode: bool) -> str:
        """Explain a single node"""
        if beginner_mode:
            explanations = {
                'Seq Scan': f"Read all rows from table '{node.relation_name or 'unknown'}'",
                'Index Scan': f"Use an index to quickly find specific rows in '{node.relation_name or 'unknown'}'",
                'Index Only Scan': f"Get data directly from an index (very fast!) for '{node.relation_name or 'unknown'}'",
                'Nested Loop': "Combine rows from two sets by checking each combination",
                'Hash Join': "Combine rows from two sets using a hash table (efficient)",
                'Merge Join': "Combine already-sorted rows from two sets",
                'Hash': "Create a temporary hash table for joining",
                'Sort': "Sort rows",
                'Aggregate': "Calculate summary values (like COUNT, SUM)",
                'Limit': "Return only the first few rows",
            }
            
            explanation = explanations.get(node.node_type, f"Perform {node.node_type} operation")
            
            if node.filter:
                explanation += f" (filtering: {node.filter})"
            
            return explanation
        else:
            explanation = f"**{node.node_type}**"
            
            if node.relation_name:
                explanation += f" on {node.relation_name}"
            
            if node.index_name:
                explanation += f" using {node.index_name}"
            
            explanation += f" - Cost: {node.total_cost:.2f}, Rows: {node.plan_rows}"
            
            if node.filter:
                explanation += f" [Filter: {node.filter}]"
            
            return explanation
    
    def _get_execution_order(self, node: PlanNode) -> List[PlanNode]:
        """Get nodes in execution order (leaf to root)"""
        result = []
        
        def traverse(n: PlanNode):
            # Process children first (leaves first)
            for child in n.children:
                traverse(child)
            result.append(n)
        
        traverse(node)
        return result
    
    def _llm_explain(self, execution_plan: ExecutionPlan, beginner_mode: bool) -> str:
        """
        Generate explanation using LLM (OpenAI/Anthropic).
        
        Args:
            execution_plan: Execution plan
            beginner_mode: If True, use simpler language
            
        Returns:
            AI-generated explanation
        """
        try:
            prompt = self._build_llm_prompt(execution_plan, beginner_mode)
            
            response = self.llm_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a database expert explaining query execution plans."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1500,
                temperature=0.7
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"LLM explanation failed: {e}. Falling back to rule-based.")
            return self._rule_based_explain(execution_plan, beginner_mode)
    
    def _build_llm_prompt(self, execution_plan: ExecutionPlan, beginner_mode: bool) -> str:
        """Build prompt for LLM"""
        prompt = f"Explain this PostgreSQL query execution plan:\n\nQuery: {execution_plan.query}\n\n"
        prompt += f"Total Cost: {execution_plan.total_cost}\n"
        
        if execution_plan.execution_time:
            prompt += f"Execution Time: {execution_plan.execution_time} ms\n"
        
        prompt += "\nPlan nodes:\n"
        for node in execution_plan.get_all_nodes():
            prompt += f"- {node.node_type}"
            if node.relation_name:
                prompt += f" on {node.relation_name}"
            prompt += f" (cost: {node.total_cost}, rows: {node.plan_rows})\n"
        
        if beginner_mode:
            prompt += "\nExplain in simple terms for someone learning databases. "
            prompt += "Use analogies and avoid jargon."
        else:
            prompt += "\nProvide a technical explanation with optimization insights."
        
        return prompt
