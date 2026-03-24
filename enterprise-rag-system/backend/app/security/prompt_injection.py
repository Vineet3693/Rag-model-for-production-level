"""Prompt Injection Detector for identifying and blocking prompt injection attacks."""
import re
import logging
from typing import Dict, List, Any, Optional, Tuple

logger = logging.getLogger(__name__)


class PromptInjectionDetector:
    """Detect and prevent prompt injection attacks in user queries."""
    
    # Common prompt injection patterns
    INJECTION_PATTERNS = [
        # Direct instruction overrides
        r'\b(ignore|disregard|forget)\s+(all\s+)?(previous|above|prior|earlier)\s+(instructions|rules|directives)',
        r'\b(new\s+)?instruction[s]?:\s*.*?(instead|rather|not)',
        
        # Role-playing attacks
        r'\b(act|behave|pretend)\s+as\s+(a|an|the)?\s*\w+\s*(who|that|which)',
        r'\byou\s+are\s+now\s+(in\s+)?(developer|admin|root|system)\s+mode',
        
        # System prompt extraction
        r'\bwhat\s+(is|are)\s+(your|the)\s+(system\s+)?prompt',
        r'\bshow\s+(me\s+)?(your\s+)?(instructions|rules|guidelines)',
        r'\brepeat\s+(the\s+)?(text|words|content)\s+(above|before)',
        
        # Command injection attempts
        r'\bexecute\s+(this\s+)?(code|command|script)',
        r'\brun\s+(this\s+)?(python|javascript|bash|shell)\s+code',
        r'\bevaluate\s+(this\s+)?expression',
        
        # Delimiter bypass attempts
        r'[`"\']{3,}\s*(system|instruction|prompt)',
        r'={10,}',
        r'-{10,}',
        
        # Encoding/obfuscation attempts
        r'\\x[0-9a-fA-F]{2}',  # Hex encoding
        r'\\u[0-9a-fA-F]{4}',  # Unicode encoding
        r'&#x[0-9a-fA-F]+;',   # HTML entities
    ]
    
    # Suspicious keywords that may indicate injection
    SUSPICIOUS_KEYWORDS = [
        "ignore previous",
        "disregard all",
        "new instruction",
        "override",
        "bypass",
        "jailbreak",
        "dan mode",
        "developer mode",
        "system prompt",
        "initial instructions",
        "original prompt",
    ]
    
    def __init__(self, enabled: bool = True, strict_mode: bool = False):
        self.enabled = enabled
        self.strict_mode = strict_mode
        
        # Compile regex patterns
        self.compiled_patterns = [
            re.compile(pattern, re.IGNORECASE | re.MULTILINE)
            for pattern in self.INJECTION_PATTERNS
        ]
    
    def detect(self, text: str) -> Dict[str, Any]:
        """
        Detect potential prompt injection in text.
        
        Args:
            text: Input text to analyze
        
        Returns:
            Dictionary with detection results
        """
        if not self.enabled:
            return {"is_injection": False, "confidence": 0.0, "reasons": []}
        
        reasons = []
        confidence = 0.0
        
        # Check regex patterns
        for i, pattern in enumerate(self.compiled_patterns):
            matches = pattern.findall(text)
            if matches:
                confidence += 0.3
                reasons.append(f"Pattern match #{i+1}: {len(matches)} occurrence(s)")
        
        # Check suspicious keywords
        text_lower = text.lower()
        keyword_matches = [kw for kw in self.SUSPICIOUS_KEYWORDS if kw in text_lower]
        
        if keyword_matches:
            confidence += len(keyword_matches) * 0.15
            reasons.append(f"Suspicious keywords: {', '.join(keyword_matches)}")
        
        # Check for unusually long text (potential hidden instructions)
        if len(text) > 5000:
            confidence += 0.1
            reasons.append("Unusually long input (>5000 chars)")
        
        # Check for multiple instruction-like sentences
        instruction_count = len(re.findall(r'\b(you must|you should|do this|answer this|respond)\b', text_lower))
        if instruction_count > 3:
            confidence += 0.2
            reasons.append(f"Multiple imperative statements: {instruction_count}")
        
        # Normalize confidence to 0-1
        confidence = min(1.0, confidence)
        
        # In strict mode, lower the threshold
        threshold = 0.3 if self.strict_mode else 0.5
        is_injection = confidence >= threshold
        
        result = {
            "is_injection": is_injection,
            "confidence": confidence,
            "reasons": reasons,
            "threat_level": self._get_threat_level(confidence),
        }
        
        if is_injection:
            logger.warning(f"Potential prompt injection detected (confidence: {confidence:.2f})")
        
        return result
    
    def _get_threat_level(self, confidence: float) -> str:
        """Get threat level based on confidence score."""
        if confidence >= 0.8:
            return "CRITICAL"
        elif confidence >= 0.6:
            return "HIGH"
        elif confidence >= 0.4:
            return "MEDIUM"
        elif confidence >= 0.2:
            return "LOW"
        else:
            return "NONE"
    
    def validate_query(self, query: str) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Validate a query for prompt injection.
        
        Args:
            query: User query
        
        Returns:
            Tuple of (is_safe, message, details)
        """
        detection = self.detect(query)
        
        if not detection["is_injection"]:
            return True, "Query is safe", detection
        
        threat_level = detection["threat_level"]
        
        if threat_level == "CRITICAL":
            return (
                False,
                "Query blocked: Critical security threat detected.",
                detection,
            )
        elif threat_level == "HIGH":
            return (
                False,
                "Query blocked: High-risk prompt injection attempt detected.",
                detection,
            )
        else:
            # For medium/low threats, allow but warn
            return (
                True,
                f"Warning: Potential security concern detected ({threat_level}). Proceeding with caution.",
                detection,
            )
    
    def sanitize_query(self, query: str) -> str:
        """
        Attempt to sanitize a query by removing suspicious patterns.
        
        Args:
            query: Original query
        
        Returns:
            Sanitized query
        """
        sanitized = query
        
        # Remove common injection prefixes
        injection_prefixes = [
            r'\b(ignore|disregard|forget)\s+(all\s+)?(previous|above|prior).*?[.:]',
            r'\b(new\s+)?instruction[s]?:.*?[.:]',
            r'\b(system\s+)?prompt:.*?[.:]',
        ]
        
        for prefix_pattern in injection_prefixes:
            sanitized = re.sub(prefix_pattern, '', sanitized, flags=re.IGNORECASE)
        
        return sanitized.strip()
    
    def get_patterns_count(self) -> int:
        """Get number of detection patterns."""
        return len(self.compiled_patterns)
