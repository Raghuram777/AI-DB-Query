"""
Formatting utilities for display and output
"""

from typing import Any, Dict, List
import json


class Formatter:
    """
    Formatting utilities for various data types.
    """
    
    @staticmethod
    def format_cost(cost: float) -> str:
        """
        Format cost value for display.
        
        Args:
            cost: Cost value
            
        Returns:
            Formatted cost string
        """
        if cost < 1:
            return f"{cost:.4f}"
        elif cost < 100:
            return f"{cost:.2f}"
        else:
            return f"{cost:,.0f}"
    
    @staticmethod
    def format_time(milliseconds: float) -> str:
        """
        Format execution time for display.
        
        Args:
            milliseconds: Time in milliseconds
            
        Returns:
            Formatted time string
        """
        if milliseconds < 1:
            return f"{milliseconds:.3f} ms"
        elif milliseconds < 1000:
            return f"{milliseconds:.2f} ms"
        elif milliseconds < 60000:
            seconds = milliseconds / 1000
            return f"{seconds:.2f} sec"
        else:
            minutes = milliseconds / 60000
            return f"{minutes:.2f} min"
    
    @staticmethod
    def format_rows(row_count: int) -> str:
        """
        Format row count for display.
        
        Args:
            row_count: Number of rows
            
        Returns:
            Formatted row count string
        """
        if row_count < 1000:
            return str(row_count)
        elif row_count < 1000000:
            return f"{row_count/1000:.1f}K"
        else:
            return f"{row_count/1000000:.1f}M"
    
    @staticmethod
    def format_percentage(value: float) -> str:
        """
        Format percentage value.
        
        Args:
            value: Percentage value (0-100)
            
        Returns:
            Formatted percentage string
        """
        return f"{value:.1f}%"
    
    @staticmethod
    def format_bytes(bytes_value: int) -> str:
        """
        Format bytes to human-readable format.
        
        Args:
            bytes_value: Number of bytes
            
        Returns:
            Formatted bytes string
        """
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes_value < 1024.0:
                return f"{bytes_value:.1f} {unit}"
            bytes_value /= 1024.0
        return f"{bytes_value:.1f} PB"
    
    @staticmethod
    def format_json(data: Dict[str, Any], indent: int = 2) -> str:
        """
        Format dictionary as pretty JSON.
        
        Args:
            data: Dictionary to format
            indent: Indentation level
            
        Returns:
            Formatted JSON string
        """
        return json.dumps(data, indent=indent, default=str)
    
    @staticmethod
    def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
        """
        Truncate text to maximum length.
        
        Args:
            text: Text to truncate
            max_length: Maximum length
            suffix: Suffix to add when truncated
            
        Returns:
            Truncated text
        """
        if len(text) <= max_length:
            return text
        return text[:max_length - len(suffix)] + suffix
    
    @staticmethod
    def format_sql(sql: str) -> str:
        """
        Basic SQL formatting for display.
        
        Args:
            sql: SQL query string
            
        Returns:
            Formatted SQL string
        """
        # Simple formatting - add newlines after keywords
        keywords = ['SELECT', 'FROM', 'WHERE', 'JOIN', 'LEFT JOIN', 
                   'RIGHT JOIN', 'INNER JOIN', 'GROUP BY', 'ORDER BY', 
                   'HAVING', 'LIMIT']
        
        formatted = sql
        for keyword in keywords:
            formatted = formatted.replace(f' {keyword} ', f'\n{keyword} ')
        
        return formatted.strip()
    
    @staticmethod
    def format_node_type(node_type: str) -> str:
        """
        Format execution plan node type for display.
        
        Args:
            node_type: Node type string
            
        Returns:
            Formatted node type
        """
        # Make it more readable
        type_map = {
            'Seq Scan': '📊 Sequential Scan',
            'Index Scan': '🔍 Index Scan',
            'Index Only Scan': '⚡ Index Only Scan',
            'Bitmap Index Scan': '🗂️ Bitmap Index Scan',
            'Bitmap Heap Scan': '📦 Bitmap Heap Scan',
            'Nested Loop': '🔄 Nested Loop',
            'Hash Join': '🔗 Hash Join',
            'Merge Join': '🔀 Merge Join',
            'Hash': '#️⃣ Hash',
            'Sort': '📈 Sort',
            'Aggregate': '🧮 Aggregate',
            'Limit': '🎯 Limit',
        }
        
        return type_map.get(node_type, f'🔹 {node_type}')
