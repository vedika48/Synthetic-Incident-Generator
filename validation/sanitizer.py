import re
import hashlib

class Sanitizer:
    def __init__(self):
        # Patterns for sensitive information
        self.pii_patterns = {
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'ip_address': r'\b(?:\d{1,3}\.){3}\d{1,3}\b',
            'credit_card': r'\b\d{4}[- ]?\d{4}[- ]?\d{4}[- ]?\d{4}\b',
            'ssn': r'\b\d{3}-\d{2}-\d{4}\b',
            'phone': r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'
        }
        
        self.salt = "superops_synthetic_data"
    
    def sanitize_text(self, text, method='hash'):
        """Sanitize text by removing or hashing PII"""
        if not isinstance(text, str):
            return text
        
        sanitized_text = text
        
        for pii_type, pattern in self.pii_patterns.items():
            matches = re.finditer(pattern, sanitized_text)
            
            for match in matches:
                original_value = match.group()
                
                if method == 'hash':
                    replacement = self._hash_value(original_value)
                elif method == 'mask':
                    replacement = self._mask_value(original_value, pii_type)
                elif method == 'remove':
                    replacement = f"[{pii_type.upper()}_REMOVED]"
                else:
                    replacement = f"[{pii_type.upper()}]"
                
                sanitized_text = sanitized_text.replace(original_value, replacement)
        
        return sanitized_text
    
    def _hash_value(self, value):
        """Hash a value for anonymization"""
        return hashlib.sha256(f"{value}{self.salt}".encode()).hexdigest()[:16]
    
    def _mask_value(self, value, pii_type):
        """Mask a PII value"""
        if pii_type == 'email':
            parts = value.split('@')
            if len(parts) == 2:
                return f"{parts[0][0]}***@{parts[1]}"
        elif pii_type == 'ip_address':
            parts = value.split('.')
            if len(parts) == 4:
                return f"{parts[0]}.{parts[1]}.***.***"
        elif pii_type == 'credit_card':
            return f"****-****-****-{value[-4:]}" if len(value) >= 4 else "****"
        elif pii_type == 'ssn':
            return f"***-**-{value[-4:]}" if len(value) >= 4 else "***-**-****"
        elif pii_type == 'phone':
            return f"***-***-{value[-4:]}" if len(value) >= 4 else "***-***-****"
        
        return "***"
    
    def sanitize_data(self, data, data_type=None):
        """Sanitize data structure"""
        if isinstance(data, dict):
            return {k: self.sanitize_data(v, data_type) for k, v in data.items()}
        elif isinstance(data, list):
            return [self.sanitize_data(item, data_type) for item in data]
        elif isinstance(data, str):
            return self.sanitize_text(data)
        else:
            return data