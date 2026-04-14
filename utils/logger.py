"""
Custom Logger Utility
"""
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


def log_info(message, extra_data=None):
    """
    Log info level message
    """
    if extra_data:
        logger.info(f"{message} - {extra_data}")
    else:
        logger.info(message)


def log_error(message, exception=None):
    """
    Log error level message
    """
    if exception:
        logger.error(f"{message} - {str(exception)}", exc_info=True)
    else:
        logger.error(message)


def log_warning(message):
    """
    Log warning level message
    """
    logger.warning(message)


def log_debug(message):
    """
    Log debug level message
    """
    logger.debug(message)


def log_api_request(request, response_status):
    """
    Log API request details
    """
    log_info(
        f"API Request: {request.method} {request.path} - Status: {response_status}",
        extra_data={
            'timestamp': datetime.now().isoformat(),
            'user': str(request.user) if request.user.is_authenticated else 'Anonymous',
            'ip': request.META.get('REMOTE_ADDR')
        }
    )
