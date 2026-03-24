"""
Text Cleaner Module
Cleans and normalizes raw text from documents
"""
import re
from typing import List, Dict, Any


class TextCleaner:
    """
    Cleans and normalizes text for better embedding and retrieval
    """
    
    def __init__(
        self,
        remove_extra_whitespace: bool = True,
        remove_special_chars: bool = False,
        normalize_unicode: bool = True,
        lowercase: bool = False,
        remove_urls: bool = True,
        remove_emails: bool = False,
        remove_phone_numbers: bool = False,
        min_word_length: int = 1,
        max_consecutive_newlines: int = 2
    ):
        self.remove_extra_whitespace = remove_extra_whitespace
        self.remove_special_chars = remove_special_chars
        self.normalize_unicode = normalize_unicode
        self.lowercase = lowercase
        self.remove_urls = remove_urls
        self.remove_emails = remove_emails
        self.remove_phone_numbers = remove_phone_numbers
        self.min_word_length = min_word_length
        self.max_consecutive_newlines = max_consecutive_newlines
    
    def clean(self, text: str) -> str:
        """
        Apply all cleaning operations to text
        """
        if not text or not isinstance(text, str):
            return ""
        
        cleaned = text
        
        # Normalize unicode characters
        if self.normalize_unicode:
            cleaned = self._normalize_unicode(cleaned)
        
        # Remove URLs
        if self.remove_urls:
            cleaned = self._remove_urls(cleaned)
        
        # Remove emails
        if self.remove_emails:
            cleaned = self._remove_emails(cleaned)
        
        # Remove phone numbers
        if self.remove_phone_numbers:
            cleaned = self._remove_phone_numbers(cleaned)
        
        # Remove special characters (optional)
        if self.remove_special_chars:
            cleaned = self._remove_special_chars(cleaned)
        
        # Convert to lowercase (optional)
        if self.lowercase:
            cleaned = cleaned.lower()
        
        # Remove extra whitespace
        if self.remove_extra_whitespace:
            cleaned = self._normalize_whitespace(cleaned)
        
        # Limit consecutive newlines
        cleaned = self._limit_newlines(cleaned)
        
        # Strip leading/trailing whitespace
        cleaned = cleaned.strip()
        
        return cleaned
    
    def _normalize_unicode(self, text: str) -> str:
        """Normalize unicode characters"""
        import unicodedata
        return unicodedata.normalize('NFKC', text)
    
    def _remove_urls(self, text: str) -> str:
        """Remove URLs from text"""
        url_pattern = r'http[s]?://\S+|www\.\S+'
        return re.sub(url_pattern, '', text, flags=re.IGNORECASE)
    
    def _remove_emails(self, text: str) -> str:
        """Remove email addresses from text"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        return re.sub(email_pattern, '', text)
    
    def _remove_phone_numbers(self, text: str) -> str:
        """Remove phone numbers from text"""
        phone_pattern = r'\b(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?)?\d{3}[-.\s]?\d{4}\b'
        return re.sub(phone_pattern, '', text)
    
    def _remove_special_chars(self, text: str) -> str:
        """Remove special characters (keep alphanumeric and basic punctuation)"""
        return re.sub(r'[^\w\s.,!?;:\-\']+', '', text)
    
    def _normalize_whitespace(self, text: str) -> str:
        """Normalize whitespace (tabs, multiple spaces, etc.)"""
        # Replace tabs with spaces
        text = text.replace('\t', ' ')
        # Replace multiple spaces with single space
        text = re.sub(r' +', ' ', text)
        # Remove spaces at beginning/end of lines
        text = re.sub(r'^ +| +$', '', text, flags=re.MULTILINE)
        return text
    
    def _limit_newlines(self, text: str) -> str:
        """Limit consecutive newlines"""
        max_newlines = '\n' * self.max_consecutive_newlines
        pattern = r'\n{' + str(self.max_consecutive_newlines + 1) + r',}'
        return re.sub(pattern, max_newlines, text)
    
    def clean_batch(self, texts: List[str]) -> List[str]:
        """Clean a batch of texts"""
        return [self.clean(text) for text in texts]
    
    def get_cleaning_stats(self, original: str, cleaned: str) -> Dict[str, Any]:
        """Get statistics about the cleaning operation"""
        return {
            "original_length": len(original),
            "cleaned_length": len(cleaned),
            "reduction_percentage": round(
                (1 - len(cleaned) / max(len(original), 1)) * 100, 2
            ),
            "original_words": len(original.split()),
            "cleaned_words": len(cleaned.split()),
            "characters_removed": len(original) - len(cleaned)
        }


class AdvancedTextCleaner(TextCleaner):
    """
    Advanced text cleaner with additional features
    """
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.paragraph_separator = kwargs.get('paragraph_separator', '\n\n')
    
    def split_into_paragraphs(self, text: str) -> List[str]:
        """Split text into paragraphs"""
        cleaned = self.clean(text)
        paragraphs = [
            p.strip() for p in cleaned.split('\n\n') 
            if p.strip()
        ]
        return paragraphs
    
    def remove_headers_footers(self, text: str) -> str:
        """Remove common header and footer patterns"""
        # Remove page numbers like "Page 1 of 10" or "- 1 -"
        text = re.sub(r'\n?\s*(Page\s+\d+(\s+of\s+\d+)?|-+\s*\d+\s*-+)\s*\n?', '\n', text)
        
        # Remove repeated lines that might be headers/footers
        lines = text.split('\n')
        line_counts = {}
        for line in lines:
            line_stripped = line.strip()
            if line_stripped and len(line_stripped) < 100:
                line_counts[line_stripped] = line_counts.get(line_stripped, 0) + 1
        
        repeated_lines = {line for line, count in line_counts.items() if count > 2}
        
        filtered_lines = []
        for line in lines:
            if line.strip() not in repeated_lines:
                filtered_lines.append(line)
        
        return '\n'.join(filtered_lines)
    
    def fix_hyphenation(self, text: str) -> str:
        """Fix hyphenated words split across lines"""
        # Match hyphen at end of line followed by newline and continuation
        pattern = r'(\w+)-\s*\n\s*(\w+)'
        return re.sub(pattern, r'\1\2', text)
    
    def clean_for_embedding(self, text: str) -> str:
        """
        Specialized cleaning for embedding generation
        Removes noise while preserving semantic meaning
        """
        cleaned = self.clean(text)
        cleaned = self.remove_headers_footers(cleaned)
        cleaned = self.fix_hyphenation(cleaned)
        return cleaned
