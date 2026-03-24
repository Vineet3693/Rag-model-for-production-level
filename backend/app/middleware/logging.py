"""
Request Logging Middleware
Logs all incoming requests and responses for debugging and monitoring
"""
import time
import logging
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from typing import Callable
import json

logger = logging.getLogger(__name__)


class LoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware to log all HTTP requests and responses
    """
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Generate request ID
        request_id = f"{time.time()}-{id(request)}"
        request.state.request_id = request_id
        
        # Log request details
        start_time = time.time()
        
        # Get client info
        client_host = request.client.host if request.client else "unknown"
        method = request.method
        path = request.url.path
        query_params = dict(request.query_params) if request.query_params else {}
        
        # Log incoming request
        logger.info(
            f"REQUEST [{request_id}] | {method} {path} | "
            f"client={client_host} | params={json.dumps(query_params)}"
        )
        
        try:
            # Process the request
            response = await call_next(request)
            
            # Calculate processing time
            process_time = time.time() - start_time
            
            # Log response details
            logger.info(
                f"RESPONSE [{request_id}] | {method} {path} | "
                f"status={response.status_code} | time={process_time:.3f}s"
            )
            
            # Add timing header
            response.headers["X-Process-Time"] = str(process_time)
            response.headers["X-Request-ID"] = request_id
            
            return response
            
        except Exception as e:
            process_time = time.time() - start_time
            logger.error(
                f"ERROR [{request_id}] | {method} {path} | "
                f"time={process_time:.3f}s | error={str(e)}",
                exc_info=True
            )
            raise


def setup_logging(level: str = "INFO"):
    """
    Setup logging configuration
    """
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Set specific loggers
    logging.getLogger("uvicorn").setLevel(logging.INFO)
    logging.getLogger("fastapi").setLevel(logging.INFO)
