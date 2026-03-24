"""Fallback handler for Groq API failures."""
import asyncio
import logging
from typing import Optional, Dict, Any, List
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

logger = logging.getLogger(__name__)


class GroqAPIError(Exception):
    """Custom exception for Groq API errors."""
    pass


class RateLimitError(GroqAPIError):
    """Exception for rate limit exceeded."""
    pass


class FallbackHandler:
    """Handle Groq API failures with retries and fallbacks."""
    
    def __init__(self, max_retries: int = 3, fallback_enabled: bool = True):
        self.max_retries = max_retries
        self.fallback_enabled = fallback_enabled
        self.retry_count = 0
        self.last_error: Optional[Exception] = None
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((GroqAPIError, RateLimitError)),
        reraise=True
    )
    async def execute_with_retry(
        self,
        func,
        *args,
        fallback_func=None,
        **kwargs
    ):
        """Execute function with retry logic and optional fallback."""
        try:
            return await func(*args, **kwargs)
        except Exception as e:
            self.last_error = e
            logger.warning(f"Groq API call failed: {str(e)}, retrying...")
            
            if isinstance(e, (GroqAPIError, RateLimitError)):
                raise
            
            # For other exceptions, try fallback if available
            if fallback_func and self.fallback_enabled:
                logger.info("Attempting fallback method...")
                try:
                    return await fallback_func(*args, **kwargs)
                except Exception as fallback_error:
                    logger.error(f"Fallback also failed: {str(fallback_error)}")
                    raise e
            
            raise
    
    def get_fallback_response(
        self,
        query: str,
        context: Optional[List[str]] = None
    ) -> str:
        """Generate a safe fallback response when all methods fail."""
        base_response = "I apologize, but I'm experiencing technical difficulties at the moment. "
        
        if context:
            base_response += (
                f"However, based on the available information, "
                f"I found {len(context)} relevant document(s). "
                "Please try your query again in a few moments."
            )
        else:
            base_response += "Please try again shortly or contact support if the issue persists."
        
        return base_response
    
    def should_use_fallback(self, error: Exception) -> bool:
        """Determine if fallback should be used based on error type."""
        if not self.fallback_enabled:
            return False
        
        # Use fallback for rate limits and timeouts
        if isinstance(error, RateLimitError):
            return True
        
        error_str = str(error).lower()
        return any(keyword in error_str for keyword in [
            "timeout",
            "rate limit",
            "service unavailable",
            "connection error"
        ])
    
    def log_error(self, error: Exception, context: Dict[str, Any]):
        """Log error with context for debugging."""
        logger.error(
            f"Groq API Error: {str(error)}",
            extra={
                "error_type": type(error).__name__,
                "context": context,
                "retry_count": self.retry_count,
            }
        )
    
    def reset(self):
        """Reset handler state."""
        self.retry_count = 0
        self.last_error = None
