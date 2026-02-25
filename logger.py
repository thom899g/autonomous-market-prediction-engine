"""
Robust logging system for the prediction engine.
Provides structured logging to stdout and Firebase.
"""
import logging
import sys
import json
from datetime import datetime
from typing import Dict, Any, Optional
import traceback

class FirebaseLogHandler(logging.Handler):
    """Custom handler to send logs to Firebase Firestore"""
    def __init__(self, firestore_client=None):
        super().__init__()
        self.firestore_client = firestore_client
        
    def emit(self, record: logging.LogRecord) -> None:
        """Emit a log record to Firebase"""
        try:
            if self.firestore_client:
                log_entry = {
                    'timestamp': datetime.utcnow().isoformat(),
                    'level': record.levelname,
                    'message': record.getMessage(),
                    'module': record.module,
                    'function': record.funcName,
                    'line': record.lineno
                }
                
                # Add exception info if present
                if record.exc_info:
                    log_entry['exception'] = traceback.format_exception(*record.exc_info)
                    
                # Add custom fields
                if hasattr(record, 'custom_fields'):
                    log_entry.update(record.custom_fields)
                
                # Write to Firebase
                collection = self.firestore_client.collection('system_logs')
                collection.add(log_entry)
        except Exception as e:
            # Fallback to stderr if Firebase fails
            print(f"Failed to log to Firebase: {e}", file=sys.stderr)

def setup_logger(
    name: str = "market_engine",
    level: str = "INFO",
    firestore_client = None,
    enable_firebase: bool = True
) -> logging.Logger:
    """
    Set up a logger with stdout and optional Firebase handlers.
    
    Args:
        name: Logger name
        level: Logging level
        firestore_client: Firebase Firestore client
        enable_firebase: Whether to enable Firebase logging
        
    Returns:
        Configured logger instance
    """