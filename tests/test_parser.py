"""
Unit tests for Query Parser Service
"""

import pytest
from src.services.query_parser import QueryParserService


class TestQueryParser:
    """Test suite for QueryParserService"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.parser = QueryParserService()
    
    def test_simple_select(self):
        """Test parsing simple SELECT query"""
        query = "SELECT id, name FROM users WHERE age > 25"
        result = self.parser.parse(query)
        
        assert result.is_valid == True
        assert result.query_type == "SELECT"
        assert "users" in result.tables
    
    def test_select_star_warning(self):
        """Test SELECT * generates warning"""
        query = "SELECT * FROM users"
        result = self.parser.parse(query)
        
        assert any("SELECT *" in w for w in result.warnings)
    
    def test_join_query(self):
        """Test parsing JOIN query"""
        query = """
        SELECT u.name, o.total 
        FROM users u 
        JOIN orders o ON u.id = o.user_id
        """
        result = self.parser.parse(query)
        
        assert result.is_valid == True
        assert len(result.tables) >= 2
        assert len(result.joins) > 0
    
    def test_invalid_query(self):
        """Test invalid SQL query"""
        query = "DELETE FROM users WHERE id = 1"
        result = self.parser.parse(query)
        
        assert result.is_valid == False
        assert len(result.validation_errors) > 0
    
    def test_empty_query(self):
        """Test empty query"""
        query = ""
        result = self.parser.parse(query)
        
        assert result.is_valid == False
        assert "empty" in result.validation_errors[0].lower()
    
    def test_query_complexity(self):
        """Test query complexity calculation"""
        simple_query = "SELECT id FROM users WHERE id = 1"
        complex_query = """
        SELECT u.name, o.total
        FROM users u
        JOIN orders o ON u.id = o.user_id
        LEFT JOIN order_items oi ON o.id = oi.order_id
        WHERE u.age > 25 AND o.status = 'completed'
        """
        
        simple_result = self.parser.parse(simple_query)
        complex_result = self.parser.parse(complex_query)
        
        simple_complexity = self.parser.get_query_complexity(simple_result)
        complex_complexity = self.parser.get_query_complexity(complex_result)
        
        assert simple_complexity == "Simple"
        assert complex_complexity in ["Medium", "Complex"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
