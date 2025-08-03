import pytest
from app.security.password_utils import hash_password, verify_password, is_valid_email


class TestPasswordUtils:
    """Test cases for password utilities"""
    
    def setup_method(self):
        """Setup test data"""
        self.test_password = "testpassword123"
        self.test_email = "test@example.com"
    
    def test_hash_password_success(self):
        """Test successful password hashing"""
        hashed = hash_password(self.test_password)
        
        # Verify hash is created
        assert hashed is not None
        assert isinstance(hashed, str)
        assert hashed != self.test_password  # Should not be plain text
        assert hashed.startswith('pbkdf2:sha256:')  # Should use correct method
    
    def test_hash_password_empty(self):
        """Test hashing empty password"""
        hashed = hash_password("")
        
        assert hashed is not None
        assert isinstance(hashed, str)
        assert hashed != ""
    
    def test_hash_password_special_characters(self):
        """Test hashing password with special characters"""
        special_password = "!@#$%^&*()_+-=[]{}|;:,.<>?"
        hashed = hash_password(special_password)
        
        assert hashed is not None
        assert isinstance(hashed, str)
        assert hashed != special_password
    
    def test_hash_password_unicode(self):
        """Test hashing password with unicode characters"""
        unicode_password = "测试密码123"
        hashed = hash_password(unicode_password)
        
        assert hashed is not None
        assert isinstance(hashed, str)
        assert hashed != unicode_password
    
    def test_verify_password_success(self):
        """Test successful password verification"""
        hashed = hash_password(self.test_password)
        result = verify_password(self.test_password, hashed)
        
        assert result is True
    
    def test_verify_password_wrong_password(self):
        """Test password verification with wrong password"""
        hashed = hash_password(self.test_password)
        result = verify_password("wrongpassword", hashed)
        
        assert result is False
    
    def test_verify_password_empty_password(self):
        """Test password verification with empty password"""
        hashed = hash_password(self.test_password)
        result = verify_password("", hashed)
        
        assert result is False
    
    def test_verify_password_empty_hash(self):
        """Test password verification with empty hash"""
        result = verify_password(self.test_password, "")
        
        assert result is False
    
    def test_verify_password_none_hash(self):
        """Test password verification with None hash"""
        result = verify_password(self.test_password, None)
        
        assert result is False
    
    def test_verify_password_case_sensitive(self):
        """Test password verification is case sensitive"""
        hashed = hash_password(self.test_password)
        
        # Test with different case
        result1 = verify_password("TESTPASSWORD123", hashed)
        result2 = verify_password("testpassword123", hashed)
        
        assert result1 is False
        assert result2 is True
    
    def test_hash_and_verify_consistency(self):
        """Test that hashing and verifying work consistently"""
        passwords = [
            "simple",
            "Complex123!",
            "very_long_password_with_many_characters_12345",
            "1234567890",
            "!@#$%^&*()",
            "test@example.com",
            "password with spaces",
            "password\twith\ttabs",
            "password\nwith\nnewlines"
        ]
        
        for password in passwords:
            hashed = hash_password(password)
            result = verify_password(password, hashed)
            assert result is True, f"Failed for password: {password}"
    
    def test_is_valid_email_valid_emails(self):
        """Test email validation with valid emails"""
        valid_emails = [
            "test@example.com",
            "user.name@domain.com",
            "user@domain.co.uk",
            "123@numbers.com",
            "test@sub.domain.com",
            "user@domain-name.com",
            "user@domain.name",
            "user@domain",
            "user@domain.com.au",
            "user@domain.co.jp"
        ]
        
        for email in valid_emails:
            result = is_valid_email(email)
            assert result is True, f"Failed for email: {email}"
    
    def test_is_valid_email_invalid_emails(self):
        """Test email validation with invalid emails"""
        invalid_emails = [
            "invalid-email",
            "test@",
            "@example.com",
            "test@.com",
            "test@example.",
            "test@example..com",
            "test@@example.com",
            "test@example@com",
            "",
            None,
            "test@example",
            "test.example.com",
            "test@example_com",
            "test@example.com.",
            ".test@example.com",
            "test@example.com..",
            "test@example..com"
        ]
        
        for email in invalid_emails:
            result = is_valid_email(email)
            assert result is False, f"Failed for email: {email}"
    
    def test_is_valid_email_edge_cases(self):
        """Test email validation with edge cases"""
        edge_cases = [
            "a@b.c",  # Minimal valid email
            "user@domain.com",  # Standard email
            "user.name@domain.com",  # With dot in local part
            "user@sub.domain.com",  # With subdomain
            "user@domain-name.com",  # With hyphen in domain
            "user@domain.co.uk",  # With country code
            "user@domain.com.au",  # With country code
            "user@domain.co.jp",  # With country code
            "user@domain.name",  # With TLD
            "user@domain",  # Without TLD (should be valid)
        ]
        
        for email in edge_cases:
            result = is_valid_email(email)
            assert result is True, f"Failed for email: {email}"
    
    def test_is_valid_email_unicode(self):
        """Test email validation with unicode characters"""
        unicode_emails = [
            "test@example.com",  # ASCII only
            "test@exämple.com",  # Unicode in domain
            "tëst@example.com",  # Unicode in local part
            "test@exämple.cöm",  # Unicode in domain and TLD
        ]
        
        # Note: The current regex only supports ASCII, so unicode emails will fail
        # This test documents the current behavior
        for email in unicode_emails:
            result = is_valid_email(email)
            # Current implementation only supports ASCII
            if email == "test@example.com":
                assert result is True, f"Failed for email: {email}"
            else:
                assert result is False, f"Failed for email: {email}"
    
    def test_is_valid_email_length(self):
        """Test email validation with different lengths"""
        # Test very short email
        short_email = "a@b.c"
        result = is_valid_email(short_email)
        assert result is True
        
        # Test very long email
        long_local = "a" * 64  # Maximum local part length
        long_email = f"{long_local}@example.com"
        result = is_valid_email(long_email)
        assert result is True
        
        # Test extremely long email
        very_long_local = "a" * 100
        very_long_email = f"{very_long_local}@example.com"
        result = is_valid_email(very_long_email)
        assert result is True  # Current regex doesn't limit length
    
    def test_password_hash_uniqueness(self):
        """Test that password hashes are unique"""
        password = "testpassword"
        hashes = set()
        
        # Generate multiple hashes for the same password
        for _ in range(10):
            hashed = hash_password(password)
            hashes.add(hashed)
        
        # All hashes should be unique due to salt
        assert len(hashes) == 10
    
    def test_different_passwords_different_hashes(self):
        """Test that different passwords produce different hashes"""
        password1 = "password1"
        password2 = "password2"
        
        hash1 = hash_password(password1)
        hash2 = hash_password(password2)
        
        assert hash1 != hash2
    
    def test_verify_password_with_old_hash_format(self):
        """Test password verification with different hash formats"""
        # Test with current format
        current_hash = hash_password(self.test_password)
        result = verify_password(self.test_password, current_hash)
        assert result is True
        
        # Test with different method (if supported)
        # This test documents that the verification works with the current method
        assert current_hash.startswith('pbkdf2:sha256:') 