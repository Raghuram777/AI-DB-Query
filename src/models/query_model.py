"""
Query Model - Represents a SQL query and its metadata
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from datetime import datetime


@dataclass
class QueryModel:
    """
    Represents a SQL query with metadata and validation status.
    """
    
    # Core query data
    raw_query: str
    sanitized_query: Optional[str] = None
    
    # Metadata
    query_id: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)
    query_type: Optional[str] = None  # SELECT, INSERT, UPDATE, DELETE
    
    # Parsing results
    is_valid: bool = False
    validation_errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    
    # Extracted components
    tables: List[str] = field(default_factory=list)
    columns: List[str] = field(default_factory=list)
    joins: List[Dict[str, str]] = field(default_factory=list)
    where_clauses: List[str] = field(default_factory=list)
    
    # Security
    is_safe: bool = True
    security_issues: List[str] = field(default_factory=list)
    
    @property
    def validation_message(self) -> Optional[str]:
        """Get validation message from errors"""
        if not self.validation_errors:
            return None
        return "; ".join(self.validation_errors)
    
    @property
    def has_security_issues(self) -> bool:
        """Check if query has security issues"""
        return not self.is_safe or len(self.security_issues) > 0
    
    def __str__(self) -> str:
        return f"Query({self.query_type}, Tables: {len(self.tables)}, Valid: {self.is_valid})"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            'raw_query': self.raw_query,
            'sanitized_query': self.sanitized_query,
            'query_id': self.query_id,
            'timestamp': self.timestamp.isoformat(),
            'query_type': self.query_type,
            'is_valid': self.is_valid,
            'validation_errors': self.validation_errors,
            'warnings': self.warnings,
            'tables': self.tables,
            'columns': self.columns,
            'joins': self.joins,
            'where_clauses': self.where_clauses,
            'is_safe': self.is_safe,
            'security_issues': self.security_issues
        }
