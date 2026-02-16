"""
Query Parser Service - Validates and parses SQL queries
"""

import sqlparse
from sqlparse.sql import IdentifierList, Identifier, Where, Comparison, Function
from sqlparse.tokens import Keyword, DML
from typing import List, Dict, Optional, Tuple
import re
import uuid
from src.models.query_model import QueryModel
from src.utils.validators import QueryValidator
from src.utils.logger import get_logger

logger = get_logger(__name__)


class QueryParserService:
    """
    Service for parsing and analyzing SQL queries.
    """
    
    def __init__(self):
        """Initialize query parser service"""
        logger.info("Query parser service initialized")
    
    def parse(self, raw_query: str) -> QueryModel:
        """
        Parse and validate SQL query.
        
        Args:
            raw_query: Raw SQL query string
            
        Returns:
            QueryModel instance with parsing results
        """
        logger.info("Parsing query")
        
        # Create query model
        query_model = QueryModel(
            raw_query=raw_query,
            query_id=str(uuid.uuid4())
        )
        
        # Validate query
        is_valid, errors, warnings = QueryValidator.validate(raw_query)
        query_model.is_valid = is_valid
        query_model.validation_errors = errors
        query_model.warnings = warnings
        
        if not is_valid:
            logger.warning(f"Query validation failed: {errors}")
            return query_model
        
        # Sanitize query
        query_model.sanitized_query = QueryValidator.sanitize_query(raw_query)
        
        # Parse query components
        try:
            self._extract_query_components(query_model)
            logger.info(f"Query parsed successfully: {query_model.query_type}")
        except Exception as e:
            logger.error(f"Query parsing failed: {e}")
            query_model.is_valid = False
            query_model.validation_errors.append(f"Parsing error: {str(e)}")
        
        return query_model
    
    def _extract_query_components(self, query_model: QueryModel):
        """
        Extract components from SQL query.
        
        Args:
            query_model: QueryModel to populate
        """
        query = query_model.sanitized_query
        
        # Parse SQL
        parsed = sqlparse.parse(query)[0]
        
        # Determine query type
        query_model.query_type = self._get_query_type(parsed)
        
        # Extract tables
        query_model.tables = self._extract_tables(parsed)
        
        # Extract columns
        query_model.columns = self._extract_columns(parsed)
        
        # Extract joins
        query_model.joins = self._extract_joins(parsed)
        
        # Extract WHERE clauses
        query_model.where_clauses = self._extract_where_clauses(parsed)
    
    def _get_query_type(self, parsed) -> str:
        """
        Determine query type (SELECT, INSERT, etc.).
        
        Args:
            parsed: Parsed SQL statement
            
        Returns:
            Query type string
        """
        for token in parsed.tokens:
            if token.ttype is DML:
                return token.value.upper()
        return "UNKNOWN"
    
    def _extract_tables(self, parsed) -> List[str]:
        """
        Extract table names from query.
        
        Args:
            parsed: Parsed SQL statement
            
        Returns:
            List of table names
        """
        tables = []
        from_seen = False
        
        for token in parsed.tokens:
            if from_seen:
                if isinstance(token, IdentifierList):
                    for identifier in token.get_identifiers():
                        table_name = identifier.get_real_name()
                        if table_name:
                            tables.append(table_name)
                elif isinstance(token, Identifier):
                    table_name = token.get_real_name()
                    if table_name:
                        tables.append(table_name)
                elif token.ttype is Keyword and token.value.upper() in ['WHERE', 'GROUP', 'ORDER', 'LIMIT']:
                    break
            
            if token.ttype is Keyword and token.value.upper() == 'FROM':
                from_seen = True
        
        return tables
    
    def _extract_columns(self, parsed) -> List[str]:
        """
        Extract column names from SELECT clause.
        
        Args:
            parsed: Parsed SQL statement
            
        Returns:
            List of column names
        """
        columns = []
        select_seen = False
        
        for token in parsed.tokens:
            if select_seen:
                if token.ttype is Keyword:
                    break
                
                if isinstance(token, IdentifierList):
                    for identifier in token.get_identifiers():
                        col_name = self._get_column_name(identifier)
                        if col_name:
                            columns.append(col_name)
                elif isinstance(token, Identifier):
                    col_name = self._get_column_name(token)
                    if col_name:
                        columns.append(col_name)
            
            if token.ttype is DML and token.value.upper() == 'SELECT':
                select_seen = True
        
        return columns
    
    def _get_column_name(self, identifier) -> Optional[str]:
        """
        Get column name from identifier.
        
        Args:
            identifier: SQL identifier
            
        Returns:
            Column name or None
        """
        if isinstance(identifier, Identifier):
            return identifier.get_real_name() or str(identifier)
        return str(identifier).strip() if str(identifier).strip() else None
    
    def _extract_joins(self, parsed) -> List[Dict[str, str]]:
        """
        Extract JOIN information.
        
        Args:
            parsed: Parsed SQL statement
            
        Returns:
            List of join dictionaries
        """
        joins = []
        query_str = str(parsed)
        
        # Match JOIN patterns
        join_pattern = r'(LEFT|RIGHT|INNER|OUTER|CROSS)?\s*JOIN\s+(\w+)\s+(?:AS\s+)?(\w+)?\s*ON\s+([^\s]+\s*=\s*[^\s]+)'
        matches = re.finditer(join_pattern, query_str, re.IGNORECASE)
        
        for match in matches:
            join_type = match.group(1) or "INNER"
            table = match.group(2)
            alias = match.group(3) or table
            condition = match.group(4)
            
            joins.append({
                'type': join_type.upper(),
                'table': table,
                'alias': alias,
                'condition': condition
            })
        
        return joins
    
    def _extract_where_clauses(self, parsed) -> List[str]:
        """
        Extract WHERE clause conditions.
        
        Args:
            parsed: Parsed SQL statement
            
        Returns:
            List of WHERE conditions
        """
        where_clauses = []
        
        for token in parsed.tokens:
            if isinstance(token, Where):
                # Extract conditions from WHERE clause
                where_str = str(token)
                # Remove 'WHERE' keyword
                where_str = where_str[5:].strip() if where_str.upper().startswith('WHERE') else where_str
                
                # Split by AND/OR
                conditions = re.split(r'\s+(?:AND|OR)\s+', where_str, flags=re.IGNORECASE)
                where_clauses.extend([c.strip() for c in conditions if c.strip()])
        
        return where_clauses
    
    def get_query_complexity(self, query_model: QueryModel) -> str:
        """
        Determine query complexity level.
        
        Args:
            query_model: Parsed query model
            
        Returns:
            Complexity level: "Simple", "Medium", "Complex"
        """
        score = 0
        
        # Number of tables
        score += len(query_model.tables)
        
        # Number of joins
        score += len(query_model.joins) * 2
        
        # Subqueries
        subquery_count = query_model.raw_query.upper().count('SELECT') - 1
        score += subquery_count * 3
        
        # Functions in WHERE
        for clause in query_model.where_clauses:
            if '(' in clause:
                score += 1
        
        # Determine complexity
        if score <= 3:
            return "Simple"
        elif score <= 8:
            return "Medium"
        else:
            return "Complex"
