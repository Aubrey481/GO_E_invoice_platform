import pytest
from app.utils.password_utils import hash_password, verify_password, is_valid_email


class TestPasswordUtils:
    """Test cases for password utility functions"""

    def test_hash_password_returns_hash(self):
        """Test that hash_password returns a hash string"""
        password = "testpassword123"
        hashed = hash_password(password)
        
        assert isinstance(hashed, str)
        assert hashed != password
        assert len(hashed) > len(password)

    def test_hash_password_different_passwords_different_hashes(self):
        """Test that different passwords produce different hashes"""
        password1 = "password1"
        password2 = "password2"
        
        hash1 = hash_password(password1)
        hash2 = hash_password(password1)
        hash3 = hash_password(password2)
        
        # Same password should produce different hashes (due to salt)
        assert hash1 != hash2
        # Different passwords should produce different hashes
        assert hash1 != hash3
        assert hash2 != hash3

    def test_verify_password_correct_password(self):
        """Test that verify_password returns True for correct password"""
        password = "correctpassword"
        hashed = hash_password(password)
        
        result = verify_password(password, hashed)
        assert result is True

    def test_verify_password_incorrect_password(self):
        """Test that verify_password returns False for incorrect password"""
        password = "correctpassword"
        wrong_password = "wrongpassword"
        hashed = hash_password(password)
        
        result = verify_password(wrong_password, hashed)
        assert result is False

    def test_verify_password_none_hash(self):
        """Test that verify_password returns False when hash is None"""
        result = verify_password("anypassword", None)
        assert result is False

    def test_verify_password_empty_string_hash(self):
        """Test that verify_password handles empty string hash"""
        result = verify_password("anypassword", "")
        assert result is False

    def test_is_valid_email_valid_emails(self):
        """Test that is_valid_email returns True for valid emails"""
        valid_emails = [
            "user@domain.com",
            "user.name@domain.com",
            "user-name@domain.com",
            "user_name@domain.com",
            "123@numbers.com",
            "user@sub.domain.com",
            "user@domain.co.uk",
            "user@domain-name.com",
            "user@domain",  # Without TLD as per requirements
            "test@example.org",
            "admin@company.com.au"
        ]
        
        for email in valid_emails:
            assert is_valid_email(email), f"Email {email} should be valid"

    def test_is_valid_email_invalid_emails(self):
        """Test that is_valid_email returns False for invalid emails"""
        invalid_emails = [
            "",  # Empty string
            None,  # None value
        ]
        
        for email in invalid_emails:
            assert not is_valid_email(email), f"Email {email} should be invalid"

    def test_is_valid_email_invalid_format(self):
        """Test that is_valid_email returns False for invalid email formats"""
        invalid_emails = [
            "invalid-email",  # No @ symbol
            "@domain.com",  # No local part
            "user@",  # No domain part
            "user@@domain.com",  # Double @
            "user@.domain.com",  # Domain starts with dot
            "user@domain.com.",  # Domain ends with dot
            "user..name@domain.com",  # Consecutive dots in local part
            "user@domain..com",  # Consecutive dots in domain
            ".user@domain.com",  # Local part starts with dot
            "user.@domain.com",  # Local part ends with dot
            "user@domain.com@",  # Multiple @ symbols
            "user name@domain.com",  # Space in local part
            "user@domain name.com",  # Space in domain
        ]
        
        for email in invalid_emails:
            assert not is_valid_email(email), f"Email {email} should be invalid"

    def test_is_valid_email_reserved_words(self):
        """Test that is_valid_email returns False for reserved domain words"""
        reserved_domains = [
            "user@example",
            "user@test",
            "user@localhost",
            "user@invalid"
        ]
        
        for email in reserved_domains:
            assert not is_valid_email(email), f"Email {email} should be invalid (reserved domain)"

    def test_is_valid_email_edge_cases(self):
        """Test edge cases for email validation"""
        edge_cases = [
            "a@b",  # Minimal valid email
            "a@b.c",  # Minimal valid email with TLD
            "very.long.email.address@very.long.domain.name.com",  # Long email
            "a" * 64 + "@domain.com",  # Very long local part
            "user@" + "a" * 63 + ".com",  # Very long domain part
        ]
        
        for email in edge_cases:
            assert is_valid_email(email), f"Email {email} should be valid"

    def test_is_valid_email_non_string_inputs(self):
        """Test that is_valid_email handles non-string inputs correctly"""
        non_string_inputs = [
            123,
            0,
            -1,
            True,
            False,
            [],
            {},
            (),
            object()
        ]
        
        for input_val in non_string_inputs:
            assert not is_valid_email(input_val), f"Non-string input {input_val} should be invalid"

    def test_password_hash_verification_roundtrip(self):
        """Test complete password hash and verify workflow"""
        original_password = "MySecurePassword123!"
        hashed = hash_password(original_password)
        
        # Verify the original password works
        assert verify_password(original_password, hashed)
        
        # Verify similar but different passwords don't work
        similar_passwords = [
            "MySecurePassword123",  # Missing !
            "mySecurePassword123!",  # Different case
            "MySecurePassword124!",  # Different number
            "MySecurePassword123! ",  # Extra space
        ]
        
        for similar_password in similar_passwords:
            assert not verify_password(similar_password, hashed), \
                f"Similar password '{similar_password}' should not verify against hash of '{original_password}'"
