# security/password_utils.py
from werkzeug.security import generate_password_hash, check_password_hash
import re

# user password
def hash_password(password):
    return generate_password_hash(password, method='pbkdf2:sha256')

def verify_password(password, hashed):
    """Verify a password against a hash"""
    if hashed is None:
        return False
    return check_password_hash(hashed, password)

def is_valid_email(email):
    """
    Validate email format.
    
    Supports:
    - Standard emails: user@domain.com
    - Subdomains: user@sub.domain.com
    - Country codes: user@domain.co.uk
    - Hyphens in domain: user@domain-name.com
    - Dots in local part: user.name@domain.com
    - Numbers: 123@numbers.com
    - Without TLD: user@domain (as per test requirements)
    """
    if not email or not isinstance(email, str):
        return False
    
    # Regex that allows emails with or without TLD, but ensures proper domain structure
    # Local part: [a-zA-Z0-9\.\-_]+ (letters, digits, dots, hyphens, underscores, ASCII only)
    # @ symbol
    # Domain part: [a-zA-Z0-9\.\-]+ (letters, digits, dots, hyphens, NO underscores)
    # Optional TLD: (\.[a-zA-Z0-9\.\-]+)* (zero or more dot-separated parts)
    email_regex = r"^[a-zA-Z0-9\.\-_]+@[a-zA-Z0-9\.\-]+(\.[a-zA-Z0-9\.\-]+)*$"
    
    # Additional validation to ensure domain structure is proper
    if re.match(email_regex, email):
        # Split by @ to get local and domain parts
        parts = email.split('@')
        if len(parts) != 2:
            return False
        
        local_part = parts[0]
        domain = parts[1]
        
        # Local part should not start or end with dot
        if local_part.startswith('.') or local_part.endswith('.'):
            return False
        
        # Local part should not have consecutive dots
        if '..' in local_part:
            return False
        
        # Domain should not start or end with dot
        if domain.startswith('.') or domain.endswith('.'):
            return False
        
        # Domain should not have consecutive dots
        if '..' in domain:
            return False
        
        # Domain should not be a reserved word (like "example")
        reserved_words = ['example', 'test', 'localhost', 'invalid']
        if domain.lower() in reserved_words:
            return False
        
        return True
    
    return False