"""
Comparison Service - Compares execution plans before and after optimization
"""

from typing import Dict, Any, List, Tuple
from src.models.plan_model import ExecutionPlan, PlanNode
from src.utils.formatters import Formatter
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ComparisonService:
    """
    Service for comparing two execution plans.
    """
    
    def __init__(self):
        """Initialize comparison service"""
        logger.info("Comparison service initialized")
    
    def compare(self, original_plan: ExecutionPlan, optimized_plan: ExecutionPlan) -> Dict[str, Any]:
        """
        Compare two execution plans comprehensively.
        
        Args:
            original_plan: Original execution plan
            optimized_plan: Optimized execution plan
            
        Returns:
            Comprehensive comparison dictionary
        """
        logger.info("Comparing execution plans")
        
        comparison = {
            'summary': self._compare_summary(original_plan, optimized_plan),
            'cost_analysis': self._compare_costs(original_plan, optimized_plan),
            'time_analysis': self._compare_times(original_plan, optimized_plan),
            'operations': self._compare_operations(original_plan, optimized_plan),
            'scans': self._compare_scans(original_plan, optimized_plan),
            'joins': self._compare_joins(original_plan, optimized_plan),
            'improvements': self._identify_improvements(original_plan, optimized_plan)
        }
        
        return comparison
    
    def _compare_summary(self, original: ExecutionPlan, optimized: ExecutionPlan) -> Dict[str, Any]:
        """Compare high-level metrics"""
        cost_diff = optimized.total_cost - original.total_cost
        cost_improvement_pct = (cost_diff / original.total_cost * 100) if original.total_cost > 0 else 0
        
        summary = {
            'original_cost': original.total_cost,
            'optimized_cost': optimized.total_cost,
            'cost_difference': cost_diff,
            'cost_improvement_percentage': -cost_improvement_pct,  # Negative = improvement
            'is_better': cost_diff < 0
        }
        
        # Add time comparison if available
        if original.execution_time and optimized.execution_time:
            time_diff = optimized.execution_time - original.execution_time
            time_improvement_pct = (time_diff / original.execution_time * 100) if original.execution_time > 0 else 0
            
            summary['original_time'] = original.execution_time
            summary['optimized_time'] = optimized.execution_time
            summary['time_difference'] = time_diff
            summary['time_improvement_percentage'] = -time_improvement_pct
            summary['time_is_better'] = time_diff < 0
        
        return summary
    
    def _compare_costs(self, original: ExecutionPlan, optimized: ExecutionPlan) -> Dict[str, Any]:
        """Detailed cost comparison"""
        original_nodes = original.get_all_nodes()
        optimized_nodes = optimized.get_all_nodes()
        
        # Get most expensive operations
        original_expensive = sorted(original_nodes, key=lambda n: n.total_cost, reverse=True)[:5]
        optimized_expensive = sorted(optimized_nodes, key=lambda n: n.total_cost, reverse=True)[:5]
        
        return {
            'original_total': original.total_cost,
            'optimized_total': optimized.total_cost,
            'original_top_costs': [
                {'type': n.node_type, 'relation': n.relation_name, 'cost': n.total_cost}
                for n in original_expensive
            ],
            'optimized_top_costs': [
                {'type': n.node_type, 'relation': n.relation_name, 'cost': n.total_cost}
                for n in optimized_expensive
            ]
        }
    
    def _compare_times(self, original: ExecutionPlan, optimized: ExecutionPlan) -> Dict[str, Any]:
        """Compare execution times"""
        result = {}
        
        if original.execution_time and optimized.execution_time:
            result['original_execution'] = original.execution_time
            result['optimized_execution'] = optimized.execution_time
            result['execution_speedup'] = original.execution_time / optimized.execution_time if optimized.execution_time > 0 else 0
        
        if original.planning_time and optimized.planning_time:
            result['original_planning'] = original.planning_time
            result['optimized_planning'] = optimized.planning_time
        
        return result
    
    def _compare_operations(self, original: ExecutionPlan, optimized: ExecutionPlan) -> Dict[str, Any]:
        """Compare operation counts"""
        original_nodes = original.get_all_nodes()
        optimized_nodes = optimized.get_all_nodes()
        
        # Count by type
        def count_by_type(nodes: List[PlanNode]) -> Dict[str, int]:
            counts = {}
            for node in nodes:
                node_type = node.node_type
                counts[node_type] = counts.get(node_type, 0) + 1
            return counts
        
        original_counts = count_by_type(original_nodes)
        optimized_counts = count_by_type(optimized_nodes)
        
        # Find differences
        all_types = set(original_counts.keys()) | set(optimized_counts.keys())
        differences = {}
        
        for op_type in all_types:
            orig_count = original_counts.get(op_type, 0)
            opt_count = optimized_counts.get(op_type, 0)
            if orig_count != opt_count:
                differences[op_type] = {
                    'original': orig_count,
                    'optimized': opt_count,
                    'change': opt_count - orig_count
                }
        
        return {
            'original_total': len(original_nodes),
            'optimized_total': len(optimized_nodes),
            'original_counts': original_counts,
            'optimized_counts': optimized_counts,
            'differences': differences
        }
    
    def _compare_scans(self, original: ExecutionPlan, optimized: ExecutionPlan) -> Dict[str, Any]:
        """Compare scan operations"""
        original_seq = original.get_sequential_scans()
        optimized_seq = optimized.get_sequential_scans()
        
        original_index = [n for n in original.get_all_nodes() if n.is_index_scan()]
        optimized_index = [n for n in optimized.get_all_nodes() if n.is_index_scan()]
        
        return {
            'sequential_scans': {
                'original': len(original_seq),
                'optimized': len(optimized_seq),
                'improvement': len(original_seq) - len(optimized_seq)
            },
            'index_scans': {
                'original': len(original_index),
                'optimized': len(optimized_index),
                'improvement': len(optimized_index) - len(original_index)
            },
            'sequential_scan_details': {
                'original': [{'table': n.relation_name, 'rows': n.plan_rows} for n in original_seq],
                'optimized': [{'table': n.relation_name, 'rows': n.plan_rows} for n in optimized_seq]
            }
        }
    
    def _compare_joins(self, original: ExecutionPlan, optimized: ExecutionPlan) -> Dict[str, Any]:
        """Compare join operations"""
        def get_joins(plan: ExecutionPlan) -> List[PlanNode]:
            return [n for n in plan.get_all_nodes() if 'Join' in n.node_type]
        
        original_joins = get_joins(original)
        optimized_joins = get_joins(optimized)
        
        return {
            'original_count': len(original_joins),
            'optimized_count': len(optimized_joins),
            'original_types': [j.node_type for j in original_joins],
            'optimized_types': [j.node_type for j in optimized_joins]
        }
    
    def _identify_improvements(self, original: ExecutionPlan, optimized: ExecutionPlan) -> List[str]:
        """Identify specific improvements"""
        improvements = []
        
        # Check cost improvement
        if optimized.total_cost < original.total_cost:
            improvement_pct = ((original.total_cost - optimized.total_cost) / original.total_cost * 100)
            improvements.append(f"✅ Overall cost reduced by {improvement_pct:.1f}%")
        
        # Check time improvement
        if original.execution_time and optimized.execution_time:
            if optimized.execution_time < original.execution_time:
                time_improvement_pct = ((original.execution_time - optimized.execution_time) / original.execution_time * 100)
                improvements.append(f"⚡ Execution time improved by {time_improvement_pct:.1f}%")
        
        # Check sequential scans
        original_seq = len(original.get_sequential_scans())
        optimized_seq = len(optimized.get_sequential_scans())
        if optimized_seq < original_seq:
            improvements.append(f"🔍 Reduced sequential scans from {original_seq} to {optimized_seq}")
        
        # Check index usage
        original_idx = len([n for n in original.get_all_nodes() if n.is_index_scan()])
        optimized_idx = len([n for n in optimized.get_all_nodes() if n.is_index_scan()])
        if optimized_idx > original_idx:
            improvements.append(f"📚 Increased index scan usage from {original_idx} to {optimized_idx}")
        
        # Check operations count
        if len(optimized.get_all_nodes()) < len(original.get_all_nodes()):
            improvements.append("🎯 Simplified execution plan with fewer operations")
        
        if not improvements:
            improvements.append("ℹ️ No significant improvements detected. Query may already be optimal.")
        
        return improvements
    
    def generate_comparison_text(self, comparison: Dict[str, Any], beginner_mode: bool = False) -> str:
        """
        Generate human-readable comparison text.
        
        Args:
            comparison: Comparison dictionary
            beginner_mode: Use simpler language
            
        Returns:
            Formatted comparison text
        """
        summary = comparison['summary']
        
        if beginner_mode:
            text = "📊 **Query Optimization Results**\n\n"
            
            if summary['is_better']:
                text += "🎉 Great news! The optimized query is faster!\n\n"
            else:
                text += "🤔 The optimization didn't improve performance. The original query might already be optimal.\n\n"
            
            text += f"**Cost Comparison:**\n"
            text += f"- Original: {Formatter.format_cost(summary['original_cost'])}\n"
            text += f"- Optimized: {Formatter.format_cost(summary['optimized_cost'])}\n"
            
            if 'cost_improvement_percentage' in summary and summary['is_better']:
                text += f"- Improvement: {abs(summary['cost_improvement_percentage']):.1f}% better! ✅\n"
            
            text += "\n**What Changed:**\n"
            for improvement in comparison['improvements']:
                text += f"{improvement}\n"
        
        else:
            text = "**Execution Plan Comparison**\n\n"
            text += f"**Cost Analysis:**\n"
            text += f"- Original Cost: {Formatter.format_cost(summary['original_cost'])}\n"
            text += f"- Optimized Cost: {Formatter.format_cost(summary['optimized_cost'])}\n"
            text += f"- Difference: {Formatter.format_cost(abs(summary['cost_difference']))} "
            text += f"({abs(summary['cost_improvement_percentage']):.1f}% {'better' if summary['is_better'] else 'worse'})\n\n"
            
            if 'time_improvement_percentage' in summary:
                text += f"**Execution Time:**\n"
                text += f"- Original: {Formatter.format_time(summary['original_time'])}\n"
                text += f"- Optimized: {Formatter.format_time(summary['optimized_time'])}\n"
                text += f"- Improvement: {abs(summary['time_improvement_percentage']):.1f}%\n\n"
            
            text += "**Key Improvements:**\n"
            for improvement in comparison['improvements']:
                text += f"- {improvement}\n"
        
        return text
