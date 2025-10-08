"""
Logging Utilities Module

This module provides structured logging with context, log rotation,
file management, and performance monitoring for the application.
"""

from typing import Dict, List, Optional, Any, Union
import logging
import logging.handlers
import json
import os
from datetime import datetime, timedelta
from pathlib import Path
import traceback
import functools
import time
from dataclasses import dataclass, asdict

logger = logging.getLogger(__name__)

@dataclass
class LogContext:
    """Logging context information."""
    user_id: str = ""
    session_id: str = ""
    store_id: str = ""
    request_id: str = ""
    operation: str = ""
    component: str = ""
    additional_data: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.additional_data is None:
            self.additional_data = {}

class ContextFilter(logging.Filter):
    """Custom filter to add context to log records."""
    
    def __init__(self, context: LogContext = None):
        super().__init__()
        self.context = context or LogContext()
    
    def filter(self, record):
        """Add context information to log record."""
        record.user_id = getattr(self.context, 'user_id', '')
        record.session_id = getattr(self.context, 'session_id', '')
        record.store_id = getattr(self.context, 'store_id', '')
        record.request_id = getattr(self.context, 'request_id', '')
        record.operation = getattr(self.context, 'operation', '')
        record.component = getattr(self.context, 'component', '')
        
        # Add additional data as JSON
        additional_data = getattr(self.context, 'additional_data', {})
        record.additional_data = json.dumps(additional_data) if additional_data else ''
        
        return True

class JSONFormatter(logging.Formatter):
    """Custom formatter for JSON structured logging."""
    
    def format(self, record):
        """Format log record as JSON."""
        log_entry = {
            'timestamp': datetime.fromtimestamp(record.created).isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno,
            'thread': record.thread,
            'process': record.process
        }
        
        # Add context information
        if hasattr(record, 'user_id'):
            log_entry['user_id'] = record.user_id
        if hasattr(record, 'session_id'):
            log_entry['session_id'] = record.session_id
        if hasattr(record, 'store_id'):
            log_entry['store_id'] = record.store_id
        if hasattr(record, 'request_id'):
            log_entry['request_id'] = record.request_id
        if hasattr(record, 'operation'):
            log_entry['operation'] = record.operation
        if hasattr(record, 'component'):
            log_entry['component'] = record.component
        if hasattr(record, 'additional_data') and record.additional_data:
            try:
                log_entry['additional_data'] = json.loads(record.additional_data)
            except json.JSONDecodeError:
                log_entry['additional_data'] = record.additional_data
        
        # Add exception information if present
        if record.exc_info:
            log_entry['exception'] = {
                'type': record.exc_info[0].__name__,
                'message': str(record.exc_info[1]),
                'traceback': traceback.format_exception(*record.exc_info)
            }
        
        return json.dumps(log_entry, ensure_ascii=False)

class Logger:
    """
    Enhanced logging utility with context and performance monitoring.
    
    Provides structured logging, log rotation, performance tracking,
    and context-aware logging for the application.
    """
    
    def __init__(self, 
                 name: str = "inventory_bot",
                 log_level: str = "INFO",
                 log_file: str = "./logs/app.log",
                 max_file_size: int = 10485760,  # 10MB
                 backup_count: int = 5,
                 enable_console: bool = True,
                 enable_json: bool = False):
        """
        Initialize the logger.
        
        Args:
            name: Logger name
            log_level: Logging level
            log_file: Log file path
            max_file_size: Maximum file size before rotation
            backup_count: Number of backup files to keep
            enable_console: Enable console logging
            enable_json: Enable JSON formatted logging
        """
        self.name = name
        self.log_level = getattr(logging, log_level.upper(), logging.INFO)
        self.log_file = log_file
        self.max_file_size = max_file_size
        self.backup_count = backup_count
        self.enable_console = enable_console
        self.enable_json = enable_json
        
        # Performance tracking
        self.performance_logs: List[Dict[str, Any]] = []
        self.max_performance_logs = 1000
        
        # Initialize logger
        self._setup_logger()
    
    def _setup_logger(self):
        """Set up the logger with handlers and formatters."""
        try:
            # Create logger
            self.logger = logging.getLogger(self.name)
            self.logger.setLevel(self.log_level)
            
            # Clear existing handlers
            self.logger.handlers.clear()
            
            # Create log directory if it doesn't exist
            log_dir = Path(self.log_file).parent
            log_dir.mkdir(parents=True, exist_ok=True)
            
            # File handler with rotation
            file_handler = logging.handlers.RotatingFileHandler(
                self.log_file,
                maxBytes=self.max_file_size,
                backupCount=self.backup_count,
                encoding='utf-8'
            )
            
            # Console handler
            if self.enable_console:
                console_handler = logging.StreamHandler()
                console_handler.setLevel(self.log_level)
                
                # Console formatter
                console_formatter = logging.Formatter(
                    '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
                )
                console_handler.setFormatter(console_formatter)
                self.logger.addHandler(console_handler)
            
            # File formatter
            if self.enable_json:
                file_formatter = JSONFormatter()
            else:
                file_formatter = logging.Formatter(
                    '%(asctime)s - %(name)s - %(levelname)s - %(message)s - '
                    'User: %(user_id)s - Session: %(session_id)s - Store: %(store_id)s'
                )
            
            file_handler.setFormatter(file_formatter)
            self.logger.addHandler(file_handler)
            
            # Add context filter
            context_filter = ContextFilter()
            self.logger.addFilter(context_filter)
            
            # Prevent propagation to root logger
            self.logger.propagate = False
            
        except Exception as e:
            print(f"Error setting up logger: {e}")
    
    def set_context(self, context: LogContext):
        """
        Set logging context for the current thread.
        
        Args:
            context: Logging context information
        """
        try:
            # Update context filter
            for handler in self.logger.handlers:
                for filter_obj in handler.filters:
                    if isinstance(filter_obj, ContextFilter):
                        filter_obj.context = context
                        break
            
        except Exception as e:
            print(f"Error setting logging context: {e}")
    
    def update_context(self, **kwargs):
        """
        Update specific context fields.
        
        Args:
            **kwargs: Context fields to update
        """
        try:
            for handler in self.logger.handlers:
                for filter_obj in handler.filters:
                    if isinstance(filter_obj, ContextFilter):
                        for key, value in kwargs.items():
                            if hasattr(filter_obj.context, key):
                                setattr(filter_obj.context, key, value)
                        break
            
        except Exception as e:
            print(f"Error updating logging context: {e}")
    
    def info(self, message: str, **kwargs):
        """Log info message with optional context."""
        self._log_with_context(logging.INFO, message, **kwargs)
    
    def debug(self, message: str, **kwargs):
        """Log debug message with optional context."""
        self._log_with_context(logging.DEBUG, message, **kwargs)
    
    def warning(self, message: str, **kwargs):
        """Log warning message with optional context."""
        self._log_with_context(logging.WARNING, message, **kwargs)
    
    def error(self, message: str, **kwargs):
        """Log error message with optional context."""
        self._log_with_context(logging.ERROR, message, **kwargs)
    
    def critical(self, message: str, **kwargs):
        """Log critical message with optional context."""
        self._log_with_context(logging.CRITICAL, message, **kwargs)
    
    def _log_with_context(self, level: int, message: str, **kwargs):
        """Log message with context information."""
        try:
            # Update context with additional data
            if kwargs:
                self.update_context(additional_data=kwargs)
            
            # Log the message
            self.logger.log(level, message)
            
        except Exception as e:
            print(f"Error logging message: {e}")
    
    def log_performance(self, operation: str, duration_ms: float, 
                       additional_data: Dict[str, Any] = None):
        """
        Log performance metrics.
        
        Args:
            operation: Operation name
            duration_ms: Duration in milliseconds
            additional_data: Additional performance data
        """
        try:
            performance_log = {
                'timestamp': datetime.now().isoformat(),
                'operation': operation,
                'duration_ms': duration_ms,
                'additional_data': additional_data or {}
            }
            
            # Add to performance logs
            self.performance_logs.append(performance_log)
            
            # Keep only recent logs
            if len(self.performance_logs) > self.max_performance_logs:
                self.performance_logs = self.performance_logs[-self.max_performance_logs:]
            
            # Log performance info
            self.info(f"Performance: {operation} took {duration_ms:.2f}ms", 
                     operation=operation, 
                     duration_ms=duration_ms,
                     **performance_log)
            
        except Exception as e:
            print(f"Error logging performance: {e}")
    
    def log_function_call(self, func_name: str, args: tuple = None, 
                         kwargs: dict = None, result: Any = None):
        """
        Log function call details.
        
        Args:
            func_name: Function name
            args: Function arguments
            kwargs: Function keyword arguments
            result: Function result
        """
        try:
            call_data = {
                'function': func_name,
                'args': str(args) if args else None,
                'kwargs': kwargs or {},
                'result_type': type(result).__name__ if result is not None else None
            }
            
            self.debug(f"Function call: {func_name}", **call_data)
            
        except Exception as e:
            print(f"Error logging function call: {e}")
    
    def log_exception(self, exception: Exception, context: str = ""):
        """
        Log exception with full traceback.
        
        Args:
            exception: Exception object
            context: Additional context information
        """
        try:
            self.error(f"Exception in {context}: {str(exception)}", 
                      exception_type=type(exception).__name__,
                      exception_message=str(exception),
                      traceback=traceback.format_exc())
            
        except Exception as e:
            print(f"Error logging exception: {e}")
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get performance statistics."""
        try:
            if not self.performance_logs:
                return {"message": "No performance data available"}
            
            # Calculate statistics
            durations = [log['duration_ms'] for log in self.performance_logs]
            
            stats = {
                'total_operations': len(self.performance_logs),
                'average_duration_ms': sum(durations) / len(durations),
                'min_duration_ms': min(durations),
                'max_duration_ms': max(durations),
                'operations_by_type': {}
            }
            
            # Group by operation type
            for log in self.performance_logs:
                op = log['operation']
                if op not in stats['operations_by_type']:
                    stats['operations_by_type'][op] = {
                        'count': 0,
                        'total_duration_ms': 0,
                        'average_duration_ms': 0
                    }
                
                stats['operations_by_type'][op]['count'] += 1
                stats['operations_by_type'][op]['total_duration_ms'] += log['duration_ms']
            
            # Calculate averages
            for op_stats in stats['operations_by_type'].values():
                op_stats['average_duration_ms'] = (
                    op_stats['total_duration_ms'] / op_stats['count']
                )
            
            return stats
            
        except Exception as e:
            return {"error": str(e)}
    
    def export_logs(self, file_path: str, 
                   start_date: datetime = None, 
                   end_date: datetime = None) -> bool:
        """
        Export logs to file.
        
        Args:
            file_path: Output file path
            start_date: Start date filter
            end_date: End date filter
            
        Returns:
            True if successful, False otherwise
        """
        try:
            exported_logs = []
            
            # Read log file
            if os.path.exists(self.log_file):
                with open(self.log_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        try:
                            if self.enable_json:
                                log_entry = json.loads(line.strip())
                            else:
                                # Parse text log entry (simplified)
                                log_entry = {'raw': line.strip()}
                            
                            # Apply date filters
                            if start_date or end_date:
                                log_timestamp = datetime.fromisoformat(
                                    log_entry.get('timestamp', '1970-01-01T00:00:00')
                                )
                                
                                if start_date and log_timestamp < start_date:
                                    continue
                                if end_date and log_timestamp > end_date:
                                    continue
                            
                            exported_logs.append(log_entry)
                            
                        except (json.JSONDecodeError, ValueError):
                            continue
            
            # Write exported logs
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(exported_logs, f, indent=2, ensure_ascii=False)
            
            return True
            
        except Exception as e:
            print(f"Error exporting logs: {e}")
            return False
    
    def clear_old_logs(self, days: int = 30) -> bool:
        """
        Clear old log files.
        
        Args:
            days: Number of days to keep
            
        Returns:
            True if successful, False otherwise
        """
        try:
            log_dir = Path(self.log_file).parent
            cutoff_date = datetime.now() - timedelta(days=days)
            
            removed_count = 0
            for log_file in log_dir.glob("*.log*"):
                if log_file.stat().st_mtime < cutoff_date.timestamp():
                    log_file.unlink()
                    removed_count += 1
            
            self.info(f"Cleared {removed_count} old log files")
            return True
            
        except Exception as e:
            self.error(f"Error clearing old logs: {e}")
            return False
    
    def get_log_stats(self) -> Dict[str, Any]:
        """Get logging statistics."""
        try:
            stats = {
                'log_file': self.log_file,
                'log_level': logging.getLevelName(self.log_level),
                'enable_console': self.enable_console,
                'enable_json': self.enable_json,
                'max_file_size_mb': self.max_file_size / (1024 * 1024),
                'backup_count': self.backup_count,
                'performance_logs_count': len(self.performance_logs)
            }
            
            # File statistics
            if os.path.exists(self.log_file):
                file_stats = os.stat(self.log_file)
                stats['current_file_size_mb'] = file_stats.st_size / (1024 * 1024)
                stats['last_modified'] = datetime.fromtimestamp(file_stats.st_mtime).isoformat()
            
            return stats
            
        except Exception as e:
            return {"error": str(e)}

def log_function_calls(logger: Logger):
    """Decorator to log function calls."""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            
            try:
                # Log function call
                logger.log_function_call(func.__name__, args, kwargs)
                
                # Execute function
                result = func(*args, **kwargs)
                
                # Log success
                duration_ms = (time.time() - start_time) * 1000
                logger.log_performance(f"{func.__name__}", duration_ms)
                
                return result
                
            except Exception as e:
                # Log error
                duration_ms = (time.time() - start_time) * 1000
                logger.log_exception(e, f"Function {func.__name__}")
                logger.log_performance(f"{func.__name__}_error", duration_ms)
                raise
        
        return wrapper
    return decorator

def create_logger(name: str = "inventory_bot", **kwargs) -> Logger:
    """
    Create a new logger instance.
    
    Args:
        name: Logger name
        **kwargs: Additional logger configuration
        
    Returns:
        Logger instance
    """
    return Logger(name=name, **kwargs)

# Global logger instance
app_logger = create_logger()
