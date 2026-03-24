"""PII Detector for identifying personally identifiable information in queries."""
import re
import logging
from typing import Dict, List, Any, Optional, Tuple

logger = logging.getLogger(__name__)


class PIIDetector:
    """Detect and redact PII in user queries and documents."""
    
    # Regex patterns for common PII types
    PATTERNS = {
        "email": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        "phone_us": r'\b(?:\+1[-.\s]?)?\(?(?:[2-9][0-8]\d)\)?[-.\s]?(?:[2-9]\d{2})[-.\s]?(\d{4})\b',
        "ssn": r'\b\d{3}-\d{2}-\d{4}\b',
        "credit_card": r'\b(?:\d{4}[-\s]?){3}\d{4}\b',
        "ip_address": r'\b(?:\d{1,3}\.){3}\d{1,3}\b',
        "date_of_birth": r'\b(?:0[1-9]|1[0-2])[/-](?:0[1-9]|[12]\d|3[01])[/-](?:19|20)\d{2}\b',
        "url": r'https?://[^\s<>"{}|\\^`\[\]]+',
        "api_key": r'\b(?:api[_-]?key|apikey|token|secret)[_-]?(?:=|:)\s*[A-Za-z0-9\-_]{16,}\b',
    }
    
    def __init__(self, enabled: bool = True, redact: bool = True):
        self.enabled = enabled
        self.redact = redact
        self.compiled_patterns = {
            name: re.compile(pattern, re.IGNORECASE)
            for name, pattern in self.PATTERNS.items()
        }
    
    def detect(self, text: str) -> Dict[str, List[Tuple[str, int, int]]]:
        """
        Detect PII in text.
        
        Args:
            text: Input text to scan
        
        Returns:
            Dictionary mapping PII type to list of (value, start, end) tuples
        """
        if not self.enabled:
            return {}
        
        findings = {}
        
        for pii_type, pattern in self.compiled_patterns.items():
            matches = []
            for match in pattern.finditer(text):
                matches.append((match.group(), match.start(), match.end()))
            
            if matches:
                findings[pii_type] = matches
        
        if findings:
            logger.warning(f"Detected PII: {list(findings.keys())}")
        
        return findings
    
    def redact(self, text: str, replacement: str = "[REDACTED]") -> str:
        """
        Redact all detected PII from text.
        
        Args:
            text: Input text
            replacement: Replacement string for redacted content
        
        Returns:
            Text with PII redacted
        """
        if not self.enabled or not self.redact:
            return text
        
        redacted_text = text
        
        for pattern in self.compiled_patterns.values():
            redacted_text = pattern.sub(replacement, redacted_text)
        
        return redacted_text
    
    def validate_query(self, query: str) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Validate a query for PII.
        
        Args:
            query: User query
        
        Returns:
            Tuple of (is_safe, message, findings)
        """
        findings = self.detect(query)
        
        if not findings:
            return True, "Query is safe", {}
        
        # Count total PII instances
        total_pii = sum(len(matches) for matches in findings.values())
        
        if self.redact:
            redacted_query = self.redact(query)
            return (
                False,
                f"Query contains {total_pii} PII instance(s). Query has been redacted.",
                {
                    "findings": findings,
                    "redacted_query": redacted_query,
                    "action_taken": "redacted",
                }
            )
        else:
            return (
                False,
                f"Query contains {total_pii} PII instance(s). Please remove sensitive information.",
                {
                    "findings": findings,
                    "action_taken": "flagged",
                }
            )
    
    def get_pii_types(self) -> List[str]:
        """Get list of PII types being detected."""
        return list(self.PATTERNS.keys())
    
    def add_pattern(self, name: str, pattern: str) -> bool:
        """
        Add a custom PII pattern.
        
        Args:
            name: Name for the pattern
            pattern: Regex pattern string
        
        Returns:
            True if successful
        """
        try:
            self.compiled_patterns[name] = re.compile(pattern, re.IGNORECASE)
            self.PATTERNS[name] = pattern
            logger.info(f"Added custom PII pattern: {name}")
            return True
        except re.error as e:
            logger.error(f"Invalid regex pattern: {str(e)}")
            return False
