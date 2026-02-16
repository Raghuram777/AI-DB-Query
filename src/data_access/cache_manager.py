"""
Cache Manager - In-memory caching for execution plans and AI explanations
"""

from typing import Any, Optional, Dict
from datetime import datetime, timedelta
import hashlib
import json
from src.utils.logger import get_logger

logger = get_logger(__name__)


class CacheManager:
    """
    Simple in-memory cache with TTL support.
    """
    
    def __init__(self, ttl_seconds: int = 3600):
        """
        Initialize cache manager.
        
        Args:
            ttl_seconds: Time-to-live for cache entries in seconds
        """
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.ttl_seconds = ttl_seconds
        logger.info(f"Cache manager initialized with TTL: {ttl_seconds}s")
    
    def _generate_key(self, query: str, prefix: str = "") -> str:
        """
        Generate cache key from query.
        
        Args:
            query: SQL query string
            prefix: Optional prefix for the key
            
        Returns:
            Cache key (hash)
        """
        # Normalize query (remove extra whitespace)
        normalized = " ".join(query.split())
        
        # Generate hash
        key = hashlib.md5(normalized.encode()).hexdigest()
        
        if prefix:
            key = f"{prefix}:{key}"
        
        return key
    
    def get(self, query: str, prefix: str = "") -> Optional[Any]:
        """
        Get cached value for query.
        
        Args:
            query: SQL query string
            prefix: Optional prefix for the key
            
        Returns:
            Cached value or None if not found/expired
        """
        key = self._generate_key(query, prefix)
        
        if key not in self.cache:
            return None
        
        entry = self.cache[key]
        
        # Check if expired
        if datetime.now() > entry['expires_at']:
            del self.cache[key]
            logger.debug(f"Cache entry expired: {key}")
            return None
        
        logger.debug(f"Cache hit: {key}")
        return entry['value']
    
    def set(self, query: str, value: Any, prefix: str = "", ttl_seconds: Optional[int] = None):
        """
        Store value in cache.
        
        Args:
            query: SQL query string
            value: Value to cache
            prefix: Optional prefix for the key
            ttl_seconds: Override default TTL
        """
        key = self._generate_key(query, prefix)
        ttl = ttl_seconds if ttl_seconds is not None else self.ttl_seconds
        
        self.cache[key] = {
            'value': value,
            'created_at': datetime.now(),
            'expires_at': datetime.now() + timedelta(seconds=ttl)
        }
        
        logger.debug(f"Cache set: {key}")
    
    def invalidate(self, query: str, prefix: str = ""):
        """
        Invalidate cache entry.
        
        Args:
            query: SQL query string
            prefix: Optional prefix for the key
        """
        key = self._generate_key(query, prefix)
        
        if key in self.cache:
            del self.cache[key]
            logger.debug(f"Cache invalidated: {key}")
    
    def clear(self):
        """Clear all cache entries"""
        self.cache.clear()
        logger.info("Cache cleared")
    
    def cleanup_expired(self):
        """Remove expired entries"""
        now = datetime.now()
        expired_keys = [
            key for key, entry in self.cache.items()
            if now > entry['expires_at']
        ]
        
        for key in expired_keys:
            del self.cache[key]
        
        if expired_keys:
            logger.info(f"Cleaned up {len(expired_keys)} expired cache entries")
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics.
        
        Returns:
            Dictionary with cache stats
        """
        now = datetime.now()
        active_entries = sum(1 for entry in self.cache.values() if now <= entry['expires_at'])
        
        return {
            'total_entries': len(self.cache),
            'active_entries': active_entries,
            'expired_entries': len(self.cache) - active_entries,
            'ttl_seconds': self.ttl_seconds
        }


# Global cache instance
_cache_instance = None


def get_cache(ttl_seconds: int = 3600) -> CacheManager:
    """
    Get global cache instance (singleton).
    
    Args:
        ttl_seconds: Time-to-live for cache entries
        
    Returns:
        CacheManager instance
    """
    global _cache_instance
    
    if _cache_instance is None:
        _cache_instance = CacheManager(ttl_seconds)
    
    return _cache_instance
