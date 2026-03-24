"""Input Validator for comprehensive query and document validation."""
import re
import logging
from typing import Dict, Any, Optional, Tuple, List

logger = logging.getLogger(__name__)


class InputValidator:
    """Validate user inputs for safety and compliance."""
    
    # Configuration
    MAX_QUERY_LENGTH = 2000
    MIN_QUERY_LENGTH = 5
    MAX_DOCUMENT_SIZE = 10 * 1024 * 1024  # 10MB
    ALLOWED_FILE_TYPES = ['pdf', 'docx', 'txt', 'csv', 'md']
    
    def __init__(
        self,
        max_query_length: int = 2000,
        min_query_length: int = 5,
        allow_special_chars: bool = True,
    ):
        self.max_query_length = max_query_length
        self.min_query_length = min_query_length
        self.allow_special_chars = allow_special_chars
    
    def validate_query(
        self,
        query: str,
        user_id: Optional[str] = None,
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Validate a user query.
        
        Args:
            query: User's query string
            user_id: Optional user ID for logging
        
        Returns:
            Tuple of (is_valid, message, details)
        """
        details = {
            "user_id": user_id,
            "query_length": len(query),
            "checks_performed": [],
        }
        
        # Check if query is empty or None
        if not query or not query.strip():
            return (
                False,
                "Query cannot be empty.",
                {**details, "error_code": "EMPTY_QUERY"},
            )
        
        # Check minimum length
        if len(query) < self.min_query_length:
            return (
                False,
                f"Query is too short. Minimum length is {self.min_query_length} characters.",
                {**details, "error_code": "QUERY_TOO_SHORT"},
            )
        
        # Check maximum length
        if len(query) > self.max_query_length:
            return (
                False,
                f"Query is too long. Maximum length is {self.max_query_length} characters.",
                {**details, "error_code": "QUERY_TOO_LONG"},
            )
        
        # Check for only whitespace
        if not query.strip():
            return (
                False,
                "Query cannot contain only whitespace.",
                {**details, "error_code": "WHITESPACE_ONLY"},
            )
        
        # Check for excessive special characters (if not allowed)
        if not self.allow_special_chars:
            special_char_count = len(re.findall(r'[^\w\s]', query))
            if special_char_count > len(query) * 0.3:  # More than 30% special chars
                return (
                    False,
                    "Query contains too many special characters.",
                    {**details, "error_code": "EXCESSIVE_SPECIAL_CHARS"},
                )
        
        # Check for SQL injection patterns
        sql_patterns = [
            r"(\b(SELECT|INSERT|UPDATE|DELETE|DROP|UNION|ALTER)\b.*\b(FROM|INTO|TABLE|DATABASE)\b)",
            r"(--|\#|\/\*)",  # SQL comments
            r"(\bOR\b\s+\d+\s*=\s*\d+)",  # OR 1=1 style
        ]
        
        for pattern in sql_patterns:
            if re.search(pattern, query, re.IGNORECASE):
                return (
                    False,
                    "Query contains potentially malicious SQL patterns.",
                    {**details, "error_code": "SQL_INJECTION_SUSPECTED"},
                )
        
        details["checks_performed"] = [
            "empty_check",
            "length_check",
            "whitespace_check",
            "special_char_check",
            "sql_injection_check",
        ]
        
        logger.debug(f"Query validated successfully for user {user_id}")
        return True, "Query is valid", details
    
    def validate_document(
        self,
        filename: str,
        file_size: int,
        file_type: Optional[str] = None,
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Validate a document upload.
        
        Args:
            filename: Name of the file
            file_size: Size in bytes
            file_type: Optional file type/extension
        
        Returns:
            Tuple of (is_valid, message, details)
        """
        details = {
            "filename": filename,
            "file_size": file_size,
            "file_type": file_type,
        }
        
        # Check file size
        if file_size <= 0:
            return (
                False,
                "File size must be greater than 0.",
                {**details, "error_code": "INVALID_FILE_SIZE"},
            )
        
        if file_size > self.MAX_DOCUMENT_SIZE:
            return (
                False,
                f"File is too large. Maximum size is {self.MAX_DOCUMENT_SIZE // (1024*1024)}MB.",
                {**details, "error_code": "FILE_TOO_LARGE"},
            )
        
        # Extract and validate file extension
        ext = filename.split('.')[-1].lower() if '.' in filename else ''
        
        if ext not in self.ALLOWED_FILE_TYPES:
            return (
                False,
                f"File type '{ext}' is not allowed. Allowed types: {', '.join(self.ALLOWED_FILE_TYPES)}",
                {**details, "error_code": "UNSUPPORTED_FILE_TYPE"},
            )
        
        # Check for suspicious filenames
        suspicious_patterns = [
            r'\.\./',  # Directory traversal
            r'[<>:"|?*]',  # Invalid Windows chars
            r'^\.',  # Hidden files
        ]
        
        for pattern in suspicious_patterns:
            if re.search(pattern, filename):
                return (
                    False,
                    "Filename contains invalid or suspicious characters.",
                    {**details, "error_code": "SUSPICIOUS_FILENAME"},
                )
        
        return True, "Document is valid", {**details, "validated": True}
    
    def validate_batch_queries(
        self,
        queries: List[str],
        max_batch_size: int = 10,
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Validate a batch of queries.
        
        Args:
            queries: List of queries
            max_batch_size: Maximum allowed batch size
        
        Returns:
            Tuple of (is_valid, message, details)
        """
        details = {
            "batch_size": len(queries),
            "max_allowed": max_batch_size,
        }
        
        # Check batch size
        if len(queries) > max_batch_size:
            return (
                False,
                f"Batch size exceeds maximum of {max_batch_size} queries.",
                {**details, "error_code": "BATCH_TOO_LARGE"},
            )
        
        if not queries:
            return (
                False,
                "Batch cannot be empty.",
                {**details, "error_code": "EMPTY_BATCH"},
            )
        
        # Validate each query
        invalid_queries = []
        for i, query in enumerate(queries):
            is_valid, msg, _ = self.validate_query(query)
            if not is_valid:
                invalid_queries.append({
                    "index": i,
                    "reason": msg,
                })
        
        if invalid_queries:
            return (
                False,
                f"{len(invalid_queries)} query(s) in batch are invalid.",
                {**details, "invalid_queries": invalid_queries},
            )
        
        return True, "All queries in batch are valid", details
    
    def sanitize_input(self, text: str) -> str:
        """
        Sanitize input by removing potentially harmful characters.
        
        Args:
            text: Input text
        
        Returns:
            Sanitized text
        """
        # Remove null bytes
        text = text.replace('\x00', '')
        
        # Normalize line endings
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        
        # Remove excessive whitespace
        text = re.sub(r'\n{3,}', '\n\n', text)
        text = re.sub(r' {2,}', ' ', text)
        
        return text.strip()
