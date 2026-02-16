"""
Logging configuration and utilities
"""

import logging
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler
from typing import Optional
import yaml


class Logger:
    """
    Centralized logger for the application.
    """
    
    _instance = None
    _loggers = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Logger, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._initialized = True
        self._setup_logging()
    
    def _setup_logging(self):
        """Setup logging configuration"""
        try:
            # Load config
            with open('config.yaml', 'r') as f:
                config = yaml.safe_load(f)
            
            log_config = config.get('logging', {})
            level = log_config.get('level', 'INFO')
            format_str = log_config.get('format', '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            log_file = log_config.get('file', 'logs/app.log')
            max_bytes = log_config.get('max_bytes', 10485760)
            backup_count = log_config.get('backup_count', 5)
            
            # Create logs directory
            log_path = Path(log_file)
            log_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Setup root logger
            root_logger = logging.getLogger()
            root_logger.setLevel(getattr(logging, level))
            
            # Console handler
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(getattr(logging, level))
            console_formatter = logging.Formatter(format_str)
            console_handler.setFormatter(console_formatter)
            
            # File handler with rotation
            file_handler = RotatingFileHandler(
                log_file,
                maxBytes=max_bytes,
                backupCount=backup_count
            )
            file_handler.setLevel(getattr(logging, level))
            file_formatter = logging.Formatter(format_str)
            file_handler.setFormatter(file_formatter)
            
            # Add handlers
            root_logger.addHandler(console_handler)
            root_logger.addHandler(file_handler)
            
        except Exception as e:
            # Fallback to basic config
            logging.basicConfig(
                level=logging.INFO,
                format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                handlers=[logging.StreamHandler(sys.stdout)]
            )
            logging.warning(f"Could not load logging config: {e}. Using defaults.")
    
    def get_logger(self, name: str) -> logging.Logger:
        """
        Get a logger instance for a specific module.
        
        Args:
            name: Name of the module/logger
            
        Returns:
            Logger instance
        """
        if name not in self._loggers:
            self._loggers[name] = logging.getLogger(name)
        return self._loggers[name]


def get_logger(name: str) -> logging.Logger:
    """
    Convenience function to get a logger.
    
    Args:
        name: Name of the module/logger
        
    Returns:
        Logger instance
    """
    logger_manager = Logger()
    return logger_manager.get_logger(name)
