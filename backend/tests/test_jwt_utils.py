import pytest
import jwt
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock
from app.utils.jwt_utils import (
    create_access_token, 
    decode_access_token, 
    token_required,
    SECRET_KEY,
    ALGORITHM,
    ACCESS_TOKEN_EXPIRE_MINUTES
)


class TestJWTUtils:
    """Test cases for JWT utility functions"""

    def test_create_access_token_default_expiry(self):
        """Test that create_access_token creates token with default expiry"""
        data = {"user_id": 123, "username": "testuser"}
        token = create_access_token(data)
        
        assert isinstance(token, str)
        assert len(token) > 0
        
        # Decode and verify the token
        decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        assert decoded["user_id"] == 123
        assert decoded["username"] == "testuser"
        assert "exp" in decoded
        
        # Check expiry is approximately correct (within 1 minute)
        expected_expiry = datetime.now() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        actual_expiry = datetime.fromtimestamp(decoded["exp"])
        time_diff = abs((expected_expiry - actual_expiry).total_seconds())
        assert time_diff < 60

    def test_create_access_token_custom_expiry(self):
        """Test that create_access_token works with custom expiry"""
        data = {"user_id": 456}
        custom_expiry = timedelta(hours=2)
        token = create_access_token(data, custom_expiry)
        
        decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        assert decoded["user_id"] == 456
        
        # Check expiry is approximately correct (within 1 minute)
        expected_expiry = datetime.now() + custom_expiry
        actual_expiry = datetime.fromtimestamp(decoded["exp"])
        time_diff = abs((expected_expiry - actual_expiry).total_seconds())
        assert time_diff < 60

    def test_create_access_token_empty_data(self):
        """Test that create_access_token works with empty data"""
        data = {}
        token = create_access_token(data)
        
        decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        assert decoded == {"exp": decoded["exp"]}  # Only expiry should be present

    def test_create_access_token_none_expiry(self):
        """Test that create_access_token works with None expiry (uses default)"""
        data = {"user_id": 789}
        token = create_access_token(data, None)
        
        decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        assert decoded["user_id"] == 789
        assert "exp" in decoded

    def test_decode_access_token_valid_token(self):
        """Test that decode_access_token successfully decodes valid token"""
        original_data = {"user_id": 123, "role": "admin"}
        token = create_access_token(original_data)
        
        decoded = decode_access_token(token)
        assert decoded is not None
        assert decoded["user_id"] == 123
        assert decoded["role"] == "admin"
        assert "exp" in decoded

    def test_decode_access_token_expired_token(self):
        """Test that decode_access_token returns None for expired token"""
        # Create a token that expires in the past
        data = {"user_id": 123}
        past_expiry = timedelta(minutes=-1)  # Expired 1 minute ago
        token = create_access_token(data, past_expiry)
        
        decoded = decode_access_token(token)
        assert decoded is None

    def test_decode_access_token_invalid_token(self):
        """Test that decode_access_token returns None for invalid token"""
        invalid_tokens = [
            "invalid.token.here",
            "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.invalid.signature",
            "not.a.jwt.token",
            "",
            None
        ]
        
        for token in invalid_tokens:
            decoded = decode_access_token(token)
            assert decoded is None, f"Invalid token '{token}' should return None"

    def test_decode_access_token_wrong_secret(self):
        """Test that decode_access_token fails with wrong secret key"""
        data = {"user_id": 123}
        token = create_access_token(data)
        
        # Try to decode with wrong secret
        with pytest.raises(jwt.InvalidTokenError):
            jwt.decode(token, "wrong_secret", algorithms=[ALGORITHM])

    def test_token_required_decorator_success(self):
        """Test that token_required decorator allows access with valid token"""
        # Mock Flask request and g
        mock_request = Mock()
        mock_request.headers = {"Authorization": "Bearer valid_token"}
        
        mock_g = Mock()
        mock_g.user_id = 123
        
        # Mock the decode function to return valid payload
        with patch('app.utils.jwt_utils.decode_access_token') as mock_decode:
            mock_decode.return_value = {"user_id": 123}
            
            # Mock Flask g
            with patch('app.utils.jwt_utils.g', mock_g):
                with patch('app.utils.jwt_utils.request', mock_request):
                    
                    # Create a mock function to decorate
                    @token_required
                    def test_function():
                        return "success"
                    
                    # Call the decorated function
                    result = test_function()
                    assert result == "success"
                    assert mock_g.user_id == 123

    def test_token_required_decorator_missing_header(self):
        """Test that token_required decorator returns 401 when Authorization header is missing"""
        mock_request = Mock()
        mock_request.headers = {}
        
        with patch('app.utils.jwt_utils.request', mock_request):
            with patch('app.utils.jwt_utils.jsonify') as mock_jsonify:
                mock_response = Mock()
                mock_jsonify.return_value = mock_response
                
                @token_required
                def test_function():
                    return "should_not_reach_here"
                
                result = test_function()
                
                # Should return the error response
                assert result == (mock_response, 401)
                mock_jsonify.assert_called_with({'error': 'Token missing'})

    def test_token_required_decorator_invalid_header_format(self):
        """Test that token_required decorator returns 401 when Authorization header format is invalid"""
        mock_request = Mock()
        mock_request.headers = {"Authorization": "InvalidFormat token123"}
        
        with patch('app.utils.jwt_utils.request', mock_request):
            with patch('app.utils.jwt_utils.jsonify') as mock_jsonify:
                mock_response = Mock()
                mock_jsonify.return_value = mock_response
                
                @token_required
                def test_function():
                    return "should_not_reach_here"
                
                result = test_function()
                
                # Should return the error response
                assert result == (mock_response, 401)
                mock_jsonify.assert_called_with({'error': 'Token missing'})

    def test_token_required_decorator_invalid_token(self):
        """Test that token_required decorator returns 401 when token is invalid"""
        mock_request = Mock()
        mock_request.headers = {"Authorization": "Bearer invalid_token"}
        
        with patch('app.utils.jwt_utils.decode_access_token') as mock_decode:
            mock_decode.return_value = None  # Invalid token
            
            with patch('app.utils.jwt_utils.request', mock_request):
                with patch('app.utils.jwt_utils.jsonify') as mock_jsonify:
                    mock_response = Mock()
                    mock_jsonify.return_value = mock_response
                    
                    @token_required
                    def test_function():
                        return "should_not_reach_here"
                    
                    result = test_function()
                    
                    # Should return the error response
                    assert result == (mock_response, 401)
                    mock_jsonify.assert_called_with({'error': 'Invalid or expired token'})

    def test_token_required_decorator_preserves_function_metadata(self):
        """Test that token_required decorator preserves function metadata"""
        @token_required
        def test_function():
            """Test function docstring"""
            pass
        
        # Check that the decorator preserves the function name and docstring
        assert test_function.__name__ == "test_function"
        assert test_function.__doc__ == "Test function docstring"

    def test_jwt_constants(self):
        """Test that JWT constants are properly defined"""
        # SECRET_KEY is now loaded from environment, so we test it's not the old hardcoded value
        assert SECRET_KEY != "your-very-secret-key"
        assert len(SECRET_KEY) > 20  # Should be a proper secret key
        assert ALGORITHM == "HS256"
        assert ACCESS_TOKEN_EXPIRE_MINUTES == 60

    def test_token_required_with_arguments(self):
        """Test that token_required decorator works with functions that have arguments"""
        mock_request = Mock()
        mock_request.headers = {"Authorization": "Bearer valid_token"}
        
        mock_g = Mock()
        mock_g.user_id = 123
        
        with patch('app.utils.jwt_utils.decode_access_token') as mock_decode:
            mock_decode.return_value = {"user_id": 123}
            
            with patch('app.utils.jwt_utils.g', mock_g):
                with patch('app.utils.jwt_utils.request', mock_request):
                    
                    @token_required
                    def test_function_with_args(arg1, arg2, kwarg1=None):
                        return f"success: {arg1}, {arg2}, {kwarg1}"
                    
                    result = test_function_with_args("value1", "value2", kwarg1="kwarg_value")
                    assert result == "success: value1, value2, kwarg_value"
                    assert mock_g.user_id == 123
