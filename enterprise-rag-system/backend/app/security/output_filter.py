"""Output Filter for filtering unsafe or inappropriate LLM outputs."""
import re
import logging
from typing import Dict, Any, Optional, Tuple, List

logger = logging.getLogger(__name__)


class OutputFilter:
    """Filter and sanitize LLM outputs for safety and compliance."""
    
    # Patterns for sensitive content
    SENSITIVE_PATTERNS = {
        "api_keys": r'\b(?:sk-[A-Za-z0-9]{32,}|ghp_[A-Za-z0-9]{36}|AKIA[0-9A-Z]{16})\b',
        "passwords": r'\b(?:password|passwd|pwd)\s*[=:]\s*\S+',
        "secrets": r'\b(?:secret|token|apikey)\s*[=:]\s*\S+',
    }
    
    # Potentially harmful content patterns
    HARMFUL_PATTERNS = [
        r'\b(how\s+to\s+(hack|crack|steal|break\s+into))\b',
        r'\b(create\s+(malware|virus|ransomware))\b',
        r'\b(make\s+a?\s+(bomb|weapon|explosive))\b',
    ]
    
    def __init__(
        self,
        enabled: bool = True,
        filter_sensitive: bool = True,
        filter_harmful: bool = True,
        custom_blocked_terms: Optional[List[str]] = None,
    ):
        self.enabled = enabled
        self.filter_sensitive = filter_sensitive
        self.filter_harmful = filter_harmful
        self.blocked_terms = custom_blocked_terms or []
        
        # Compile patterns
        self.compiled_sensitive = {
            name: re.compile(pattern, re.IGNORECASE)
            for name, pattern in self.SENSITIVE_PATTERNS.items()
        }
        
        self.compiled_harmful = [
            re.compile(pattern, re.IGNORECASE)
            for pattern in self.HARMFUL_PATTERNS
        ]
    
    def filter_output(
        self,
        text: str,
        replacement: str = "[FILTERED]",
    ) -> Tuple[str, Dict[str, Any]]:
        """
        Filter sensitive and harmful content from output.
        
        Args:
            text: LLM output text
            replacement: Replacement string for filtered content
        
        Returns:
            Tuple of (filtered_text, metadata)
        """
        if not self.enabled:
            return text, {"filtered": False, "reasons": []}
        
        filtered_text = text
        reasons = []
        filters_applied = []
        
        # Filter sensitive information
        if self.filter_sensitive:
            for name, pattern in self.compiled_sensitive.items():
                matches = pattern.findall(filtered_text)
                if matches:
                    filtered_text = pattern.sub(replacement, filtered_text)
                    reasons.append(f"Filtered {len(matches)} {name} occurrence(s)")
                    filters_applied.append(name)
        
        # Check for harmful content
        if self.filter_harmful:
            for pattern in self.compiled_harmful:
                matches = pattern.findall(filtered_text)
                if matches:
                    # Don't replace, just flag
                    reasons.append(f"Detected potentially harmful content pattern")
                    filters_applied.append("harmful_content_detected")
        
        # Check custom blocked terms
        for term in self.blocked_terms:
            if term.lower() in filtered_text.lower():
                filtered_text = re.sub(
                    re.escape(term),
                    replacement,
                    filtered_text,
                    flags=re.IGNORECASE
                )
                reasons.append(f"Blocked term: {term}")
                filters_applied.append(f"blocked_term:{term}")
        
        metadata = {
            "filtered": len(filters_applied) > 0,
            "filters_applied": filters_applied,
            "reasons": reasons,
            "original_length": len(text),
            "filtered_length": len(filtered_text),
        }
        
        if metadata["filtered"]:
            logger.info(f"Output filtered: {reasons}")
        
        return filtered_text, metadata
    
    def validate_output(
        self,
        text: str,
        min_length: int = 10,
        max_length: int = 10000,
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Validate LLM output for quality and safety.
        
        Args:
            text: LLM output text
            min_length: Minimum acceptable length
            max_length: Maximum acceptable length
        
        Returns:
            Tuple of (is_valid, message, details)
        """
        details = {
            "length": len(text),
            "checks_performed": [],
        }
        
        # Check length
        if len(text) < min_length:
            return (
                False,
                f"Output is too short ({len(text)} chars, minimum {min_length}).",
                {**details, "error_code": "OUTPUT_TOO_SHORT"},
            )
        
        if len(text) > max_length:
            return (
                False,
                f"Output is too long ({len(text)} chars, maximum {max_length}).",
                {**details, "error_code": "OUTPUT_TOO_LONG"},
            )
        
        # Check for empty or whitespace-only
        if not text.strip():
            return (
                False,
                "Output is empty or contains only whitespace.",
                {**details, "error_code": "EMPTY_OUTPUT"},
            )
        
        # Check for repetitive content
        words = text.split()
        if len(words) > 50:
            unique_ratio = len(set(words)) / len(words)
            if unique_ratio < 0.3:  # Less than 30% unique words
                return (
                    False,
                    "Output appears to be highly repetitive.",
                    {**details, "error_code": "REPETITIVE_OUTPUT", "unique_ratio": unique_ratio},
                )
        
        # Check for harmful content
        if self.filter_harmful:
            for pattern in self.compiled_harmful:
                if pattern.search(text):
                    return (
                        False,
                        "Output contains potentially harmful content.",
                        {**details, "error_code": "HARMFUL_CONTENT"},
                    )
        
        details["checks_performed"] = [
            "length_check",
            "empty_check",
            "repetition_check",
            "harmful_content_check",
        ]
        
        return True, "Output is valid", details
    
    def add_blocked_term(self, term: str) -> bool:
        """
        Add a term to the blocked list.
        
        Args:
            term: Term to block
        
        Returns:
            True if successful
        """
        if term and term not in self.blocked_terms:
            self.blocked_terms.append(term)
            logger.info(f"Added blocked term: {term}")
            return True
        return False
    
    def remove_blocked_term(self, term: str) -> bool:
        """
        Remove a term from the blocked list.
        
        Args:
            term: Term to remove
        
        Returns:
            True if removed
        """
        if term in self.blocked_terms:
            self.blocked_terms.remove(term)
            logger.info(f"Removed blocked term: {term}")
            return True
        return False
    
    def get_filter_stats(self) -> Dict[str, Any]:
        """Get statistics about configured filters."""
        return {
            "enabled": self.enabled,
            "filter_sensitive": self.filter_sensitive,
            "filter_harmful": self.filter_harmful,
            "sensitive_patterns_count": len(self.compiled_sensitive),
            "harmful_patterns_count": len(self.compiled_harmful),
            "blocked_terms_count": len(self.blocked_terms),
        }
