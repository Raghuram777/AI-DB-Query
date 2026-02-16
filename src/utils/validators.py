"""
Validation utilities for SQL queries and inputs
"""

import re
from typing import List, Tuple
from src.utils.logger import get_logger

logger = get_logger(__name__)


class QueryValidator:
    """
    Validates SQL queries for safety and correctness.
    """
    
    # Dangerous SQL keywords that could modify data
    DANGEROUS_KEYWORDS = [
        'DROP', 'DELETE', 'TRUNCATE', 'ALTER', 'CREATE',
        'INSERT', 'UPDATE', 'GRANT', 'REVOKE'
    ]
    
    # SQL injection patterns
    INJECTION_PATTERNS = [
        r"('.+--)",
        r"(;.*--)",
        r"(union.*select)",
        r"(exec\s*\()",
        r"(execute\s*\()",
    ]
    
    @staticmethod
    def is_select_only(query: str) -> bool:
        """
        Check if the query is a SELECT-only query.
        
        Args:
            query: SQL query string
            
        Returns:
            True if query is SELECT-only
        """
        # Remove comments
        query_no_comments = re.sub(r'--.*$', '', query, flags=re.MULTILINE)
        query_no_comments = re.sub(r'/\*.*?\*/', '', query_no_comments, flags=re.DOTALL)
        
        # Check for dangerous keywords
        query_upper = query_no_comments.upper()
        
        for keyword in QueryValidator.DANGEROUS_KEYWORDS:
            if keyword in query_upper:
                logger.warning(f"Dangerous keyword detected: {keyword}")
                return False
        
        return True
    
    @staticmethod
    def check_sql_injection(query: str) -> Tuple[bool, List[str]]:
        """
        Check for potential SQL injection patterns.
        
        Args:
            query: SQL query string
            
        Returns:
            Tuple of (is_safe, list_of_detected_patterns)
        """
        detected_patterns = []
        
        query_lower = query.lower()
        
        for pattern in QueryValidator.INJECTION_PATTERNS:
            matches = re.findall(pattern, query_lower, re.IGNORECASE)
            if matches:
                detected_patterns.append(f"Suspicious pattern: {pattern}")
                logger.warning(f"Potential SQL injection pattern: {pattern}")
        
        is_safe = len(detected_patterns) == 0
        return is_safe, detected_patterns
    
    @staticmethod
    def validate_query_length(query: str, max_length: int = 10000) -> bool:
        """
        Validate query length.
        
        Args:
            query: SQL query string
            max_length: Maximum allowed length
            
        Returns:
            True if valid length
        """
        if len(query) > max_length:
            logger.warning(f"Query too long: {len(query)} > {max_length}")
            return False
        return True
    
    @staticmethod
    def sanitize_query(query: str) -> str:
        """
        Sanitize query by removing potentially dangerous elements.
        
        Args:
            query: SQL query string
            
        Returns:
            Sanitized query
        """
        # Remove leading/trailing whitespace
        sanitized = query.strip()
        
        # Remove multiple spaces
        sanitized = re.sub(r'\s+', ' ', sanitized)
        
        # Remove semicolons at the end (to prevent multiple statements)
        sanitized = sanitized.rstrip(';')
        
        return sanitized
    
    @staticmethod
    def validate(query: str, max_length: int = 10000) -> Tuple[bool, List[str], List[str]]:
        """
        Comprehensive query validation.
        
        Args:
            query: SQL query string
            max_length: Maximum allowed length
            
        Returns:
            Tuple of (is_valid, errors, warnings)
        """
        errors = []
        warnings = []
        
        # Check if empty
        if not query or not query.strip():
            errors.append("Query is empty")
            return False, errors, warnings
        
        # Check length
        if not QueryValidator.validate_query_length(query, max_length):
            errors.append(f"Query exceeds maximum length of {max_length} characters")
        
        # Check if SELECT only
        if not QueryValidator.is_select_only(query):
            errors.append("Only SELECT queries are allowed")
        
        # Check for SQL injection
        is_safe, injection_patterns = QueryValidator.check_sql_injection(query)
        if not is_safe:
            errors.extend(injection_patterns)
        
        # Add warnings for common issues
        if 'SELECT *' in query.upper():
            warnings.append("Using SELECT * is not recommended")
        
        if 'WHERE' not in query.upper() and 'SELECT' in query.upper():
            warnings.append("Query lacks WHERE clause - may return many rows")
        
        is_valid = len(errors) == 0
        
        return is_valid, errors, warnings


class InputValidator:
    """
    Validates user inputs.
    """
    
    @staticmethod
    def validate_connection_params(host: str, port: int, database: str, user: str) -> Tuple[bool, List[str]]:
        """
        Validate database connection parameters.
        
        Args:
            host: Database host
            port: Database port
            database: Database name
            user: Database user
            
        Returns:
            Tuple of (is_valid, errors)
        """
        errors = []
        
        if not host or not host.strip():
            errors.append("Host cannot be empty")
        
        if not isinstance(port, int) or port < 1 or port > 65535:
            errors.append("Port must be between 1 and 65535")
        
        if not database or not database.strip():
            errors.append("Database name cannot be empty")
        
        if not user or not user.strip():
            errors.append("User cannot be empty")
        
        is_valid = len(errors) == 0
        return is_valid, errors
