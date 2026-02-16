"""
Optimization Model - Represents optimization recommendations
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from enum import Enum


class OptimizationType(Enum):
    """Types of optimizations"""
    INDEX = "index"
    QUERY_REWRITE = "query_rewrite"
    JOIN_ORDER = "join_order"
    PARTITION = "partition"
    MATERIALIZED_VIEW = "materialized_view"
    QUERY_HINT = "query_hint"


class Severity(Enum):
    """Severity levels for issues and recommendations"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


@dataclass
class AntiPattern:
    """
    Represents a detected anti-pattern in a query.
    """
    
    # Pattern identification
    pattern_type: str
    severity: Severity
    
    # Description
    title: str
    description: str
    
    # Location
    line_number: Optional[int] = None
    column_number: Optional[int] = None
    affected_code: Optional[str] = None
    
    # Impact
    performance_impact: str = "Unknown"
    estimated_impact: Optional[str] = None  # e.g., "10x slower"
    
    # Resolution
    recommendation: str = ""
    fix_example: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'pattern_type': self.pattern_type,
            'severity': self.severity.value,
            'title': self.title,
            'description': self.description,
            'line_number': self.line_number,
            'column_number': self.column_number,
            'affected_code': self.affected_code,
            'performance_impact': self.performance_impact,
            'estimated_impact': self.estimated_impact,
            'recommendation': self.recommendation,
            'fix_example': self.fix_example
        }


@dataclass
class IndexRecommendation:
    """
    Represents a recommendation to create an index.
    """
    
    # Index details
    table_name: str
    columns: List[str]
    index_type: str = "btree"  # btree, hash, gin, gist, etc.
    
    # Reasoning
    reason: str = ""
    expected_benefit: str = ""
    
    # Cost-benefit
    estimated_performance_gain: Optional[str] = None  # e.g., "50% faster"
    estimated_storage_cost: Optional[str] = None
    estimated_write_overhead: Optional[str] = None
    
    # DDL
    create_index_ddl: str = ""
    
    # Priority
    priority: Severity = Severity.MEDIUM
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'table_name': self.table_name,
            'columns': self.columns,
            'index_type': self.index_type,
            'reason': self.reason,
            'expected_benefit': self.expected_benefit,
            'estimated_performance_gain': self.estimated_performance_gain,
            'estimated_storage_cost': self.estimated_storage_cost,
            'estimated_write_overhead': self.estimated_write_overhead,
            'create_index_ddl': self.create_index_ddl,
            'priority': self.priority.value
        }


@dataclass
class QueryRewrite:
    """
    Represents a suggested query rewrite.
    """
    
    # Original and rewritten queries
    original_query: str
    rewritten_query: str
    
    # Reasoning
    reason: str
    optimization_type: str
    
    # Expected impact
    expected_improvement: str = ""
    estimated_speedup: Optional[str] = None
    
    # Explanation
    explanation: str = ""
    trade_offs: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'original_query': self.original_query,
            'rewritten_query': self.rewritten_query,
            'reason': self.reason,
            'optimization_type': self.optimization_type,
            'expected_improvement': self.expected_improvement,
            'estimated_speedup': self.estimated_speedup,
            'explanation': self.explanation,
            'trade_offs': self.trade_offs
        }


@dataclass
class OptimizationResult:
    """
    Complete optimization analysis result.
    """
    
    # Input query
    original_query: str
    
    # Detected issues
    anti_patterns: List[AntiPattern] = field(default_factory=list)
    
    # Recommendations
    index_recommendations: List[IndexRecommendation] = field(default_factory=list)
    query_rewrites: List[QueryRewrite] = field(default_factory=list)
    
    # Additional suggestions
    general_recommendations: List[str] = field(default_factory=list)
    
    # Summary
    total_issues: int = 0
    critical_issues: int = 0
    optimization_potential: str = "Low"  # Low, Medium, High
    
    def calculate_summary(self):
        """Calculate summary statistics"""
        self.total_issues = len(self.anti_patterns)
        self.critical_issues = sum(
            1 for ap in self.anti_patterns 
            if ap.severity in [Severity.CRITICAL, Severity.HIGH]
        )
        
        # Determine optimization potential
        if self.critical_issues > 0 or len(self.index_recommendations) > 2:
            self.optimization_potential = "High"
        elif len(self.anti_patterns) > 0 or len(self.index_recommendations) > 0:
            self.optimization_potential = "Medium"
        else:
            self.optimization_potential = "Low"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        self.calculate_summary()
        return {
            'original_query': self.original_query,
            'anti_patterns': [ap.to_dict() for ap in self.anti_patterns],
            'index_recommendations': [ir.to_dict() for ir in self.index_recommendations],
            'query_rewrites': [qr.to_dict() for qr in self.query_rewrites],
            'general_recommendations': self.general_recommendations,
            'total_issues': self.total_issues,
            'critical_issues': self.critical_issues,
            'optimization_potential': self.optimization_potential
        }
