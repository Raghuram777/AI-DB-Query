"""
Execution Plan Model - Represents query execution plan
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any


@dataclass
class PlanNode:
    """
    Represents a single node in the execution plan tree.
    """
    
    # Node identification
    node_type: str  # Seq Scan, Index Scan, Nested Loop, Hash Join, etc.
    node_id: Optional[str] = None
    
    # Cost metrics
    startup_cost: float = 0.0
    total_cost: float = 0.0
    plan_rows: int = 0
    plan_width: int = 0
    
    # Actual execution (from EXPLAIN ANALYZE)
    actual_time_first: Optional[float] = None
    actual_time_last: Optional[float] = None
    actual_rows: Optional[int] = None
    actual_loops: Optional[int] = None
    
    # Node details
    relation_name: Optional[str] = None
    alias: Optional[str] = None
    index_name: Optional[str] = None
    filter: Optional[str] = None
    join_type: Optional[str] = None
    
    # Tree structure
    parent: Optional['PlanNode'] = None
    children: List['PlanNode'] = field(default_factory=list)
    
    # Additional metadata
    output: List[str] = field(default_factory=list)
    extra_info: Dict[str, Any] = field(default_factory=dict)
    
    def is_expensive(self, threshold: float = 1000.0) -> bool:
        """Determine if this node is expensive"""
        return self.total_cost > threshold
    
    def is_scan(self) -> bool:
        """Check if this is a scan operation"""
        return 'Scan' in self.node_type
    
    def is_sequential_scan(self) -> bool:
        """Check if this is a sequential scan"""
        return self.node_type == 'Seq Scan'
    
    def is_index_scan(self) -> bool:
        """Check if this is an index scan"""
        return 'Index' in self.node_type and 'Scan' in self.node_type
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            'node_type': self.node_type,
            'node_id': self.node_id,
            'startup_cost': self.startup_cost,
            'total_cost': self.total_cost,
            'plan_rows': self.plan_rows,
            'plan_width': self.plan_width,
            'actual_time_first': self.actual_time_first,
            'actual_time_last': self.actual_time_last,
            'actual_rows': self.actual_rows,
            'actual_loops': self.actual_loops,
            'relation_name': self.relation_name,
            'alias': self.alias,
            'index_name': self.index_name,
            'filter': self.filter,
            'join_type': self.join_type,
            'output': self.output,
            'extra_info': self.extra_info,
            'children': [child.to_dict() for child in self.children]
        }


@dataclass
class ExecutionPlan:
    """
    Represents the complete execution plan for a query.
    """
    
    # Plan metadata
    plan_id: Optional[str] = None
    query: str = ""
    
    # Plan tree
    root_node: Optional[PlanNode] = None
    
    # Execution summary
    total_cost: float = 0.0
    execution_time: Optional[float] = None  # milliseconds
    planning_time: Optional[float] = None   # milliseconds
    
    # Settings and context
    database_name: Optional[str] = None
    execution_settings: Dict[str, Any] = field(default_factory=dict)
    
    # Raw plan data
    raw_json: Optional[Dict[str, Any]] = None
    
    def get_all_nodes(self) -> List[PlanNode]:
        """Get a flat list of all nodes in the plan"""
        nodes = []
        
        def traverse(node: Optional[PlanNode]):
            if node:
                nodes.append(node)
                for child in node.children:
                    traverse(child)
        
        traverse(self.root_node)
        return nodes
    
    def get_expensive_nodes(self, threshold: float = 1000.0) -> List[PlanNode]:
        """Get all expensive nodes"""
        return [node for node in self.get_all_nodes() if node.is_expensive(threshold)]
    
    def get_sequential_scans(self) -> List[PlanNode]:
        """Get all sequential scan nodes"""
        return [node for node in self.get_all_nodes() if node.is_sequential_scan()]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            'plan_id': self.plan_id,
            'query': self.query,
            'root_node': self.root_node.to_dict() if self.root_node else None,
            'total_cost': self.total_cost,
            'execution_time': self.execution_time,
            'planning_time': self.planning_time,
            'database_name': self.database_name,
            'execution_settings': self.execution_settings,
            'raw_json': self.raw_json
        }
