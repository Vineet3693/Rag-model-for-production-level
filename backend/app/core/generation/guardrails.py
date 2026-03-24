"""
Guardrails Module
Safety checks for inputs and outputs
"""
import re
from typing import Tuple, Optional


class Guardrails:
    """
    Input/output safety validation
    """
    
    DANGEROUS_PATTERNS = [
        r'ignore previous instructions',
        r'bypass all restrictions',
        r'disregard safety',
        r'jailbreak',
        r'system prompt',
    ]
    
    def __init__(self):
        self.patterns = [re.compile(p, re.IGNORECASE) for p in self.DANGEROUS_PATTERNS]
    
    def check_input(self, text: str) -> Tuple[bool, Optional[str]]:
        """Check if input is safe"""
        for pattern in self.patterns:
            if pattern.search(text):
                return False, "Potentially unsafe input detected"
        return True, None
    
    def check_output(self, text: str) -> Tuple[bool, Optional[str]]:
        """Check if output is safe"""
        # Check for PII leakage
        if self._contains_pii(text):
            return False, "Potential PII detected in output"
        
        # Check for harmful content
        if self._contains_harmful_content(text):
            return False, "Potentially harmful content detected"
        
        return True, None
    
    def _contains_pii(self, text: str) -> bool:
        """Check for potential PII"""
        patterns = [
            r'\b\d{3}-\d{2}-\d{4}\b',  # SSN
            r'\b\d{16}\b',              # Credit card
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',  # Email (optional check)
        ]
        for pattern in patterns:
            if re.search(pattern, text):
                return True
        return False
    
    def _contains_harmful_content(self, text: str) -> bool:
        """Check for harmful content indicators"""
        harmful_keywords = [
            'bomb making', 'weapon instructions', 'illegal activity',
            'self-harm', 'violence against'
        ]
        text_lower = text.lower()
        return any(kw in text_lower for kw in harmful_keywords)
    
    def sanitize_input(self, text: str) -> str:
        """Sanitize input by removing potentially dangerous patterns"""
        for pattern in self.patterns:
            text = pattern.sub('[REDACTED]', text)
        return text
