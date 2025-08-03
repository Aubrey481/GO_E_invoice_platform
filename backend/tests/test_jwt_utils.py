import pytest
import jwt
from datetime import datetime, timedelta
from unittest.mock import patch, Mock
from app.security.jwt_utils import create_access_token, decode_access_token, token_required
from flask import Flask, request, jsonify


class TestJWTUtils:
    """Test cases for JWT utilities"""
    
    def setup_method(self):
        """Setup test data"""
        self.test_data = {"user_id": 1}
        self.test_token = "test_token"
    
    def test_create_access_token_success(self):
        """Test successful access token creation"""
        token = create_access_token(self.test_data)
        
        # Verify token is created
        assert token is not None
        assert isinstance(token, str)
        
        # Decode and verify payload
        payload = jwt.decode(token, "your-very-secret-key", algorithms=["HS256"])
        assert payload["user_id"] == 1
        assert "exp" in payload
    
    def test_create_access_token_with_custom_expiry(self):
        """Test access token creation with custom expiry"""
        custom_expiry = timedelta(hours=2)
        token = create_access_token(self.test_data, expires_delta=custom_expiry)
        
        # Decode and verify expiry
        payload = jwt.decode(token, "your-very-secret-key", algorithms=["HS256"])
        exp_time = datetime.fromtimestamp(payload["exp"])
        now = datetime.utcnow()
        
        # Token should expire in approximately 2 hours
        time_diff = exp_time - now
        assert timedelta(hours=1, minutes=59) < time_diff < timedelta(hours=2, minutes=1)
    
    def test_create_access_token_empty_data(self):
        """Test access token creation with empty data"""
        token = create_access_token({})
        
        assert token is not None
        payload = jwt.decode(token, "your-very-secret-key", algorithms=["HS256"])
        assert payload == {"exp": payload["exp"]}  # Only expiry should be present
    
    def test_decode_access_token_success(self):
        """Test successful token decoding"""
        # Create a valid token
        token = create_access_token(self.test_data)
        
        # Decode the token
        payload = decode_access_token(token)
        
        assert payload is not None
        assert payload["user_id"] == 1
        assert "exp" in payload
    
    def test_decode_access_token_expired(self):
        """Test decoding expired token"""
        # Create an expired token
        expired_data = self.test_data.copy()
        expired_data["exp"] = datetime.utcnow() - timedelta(hours=1)
        expired_token = jwt.encode(expired_data, "your-very-secret-key", algorithm="HS256")
        
        # Try to decode expired token
        payload = decode_access_token(expired_token)
        
        assert payload is None
    
    def test_decode_access_token_invalid(self):
        """Test decoding invalid token"""
        # Test with invalid token
        invalid_tokens = [
            "invalid_token",
            "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.invalid",
            "",
            None
        ]
        
        for token in invalid_tokens:
            payload = decode_access_token(token)
            assert payload is None
    
    def test_decode_access_token_wrong_secret(self):
        """Test decoding token with wrong secret"""
        # Create token with correct secret
        token = create_access_token(self.test_data)
        
        # Try to decode with wrong secret
        with pytest.raises(jwt.InvalidTokenError):
            jwt.decode(token, "wrong-secret", algorithms=["HS256"])
    
    def test_token_required_success(self):
        """Test successful token validation"""
        app = Flask(__name__)
        
        with app.test_request_context():
            # Mock request headers
            with patch('app.security.jwt_utils.request') as mock_request:
                mock_request.headers = {"Authorization": "Bearer test_token"}
                
                # Mock decode function
                with patch('app.security.jwt_utils.decode_access_token') as mock_decode:
                    mock_decode.return_value = {"user_id": 1}
                    
                    # Mock Flask g
                    with patch('app.security.jwt_utils.g') as mock_g:
                        # Create a test function
                        @token_required
                        def test_function():
                            return "success"
                        
                        # Call the decorated function
                        result = test_function()
                        
                        assert result == "success"
                        assert mock_g.user_id == 1
    
    def test_token_required_missing_token(self):
        """Test token validation with missing token"""
        app = Flask(__name__)
        
        with app.test_request_context():
            # Mock request headers without token
            with patch('app.security.jwt_utils.request') as mock_request:
                mock_request.headers = {}
                
                # Mock jsonify
                with patch('app.security.jwt_utils.jsonify') as mock_jsonify:
                    mock_jsonify.return_value = {"error": "Token missing"}
                    
                    # Create a test function
                    @token_required
                    def test_function():
                        return "success"
                    
                    # Call the decorated function
                    result = test_function()
                    
                    # Should return error response
                    assert result is not None
                    mock_jsonify.assert_called_with({"error": "Token missing"})
    
    def test_token_required_invalid_format(self):
        """Test token validation with invalid format"""
        app = Flask(__name__)
        
        with app.test_request_context():
            # Mock request headers with invalid format
            with patch('app.security.jwt_utils.request') as mock_request:
                mock_request.headers = {"Authorization": "InvalidFormat test_token"}
                
                # Mock jsonify
                with patch('app.security.jwt_utils.jsonify') as mock_jsonify:
                    mock_jsonify.return_value = {"error": "Token missing"}
                    
                    # Create a test function
                    @token_required
                    def test_function():
                        return "success"
                    
                    # Call the decorated function
                    result = test_function()
                    
                    # Should return error response
                    assert result is not None
                    mock_jsonify.assert_called_with({"error": "Token missing"})
    
    def test_token_required_invalid_token(self):
        """Test token validation with invalid token"""
        app = Flask(__name__)
        
        with app.test_request_context():
            # Mock request headers
            with patch('app.security.jwt_utils.request') as mock_request:
                mock_request.headers = {"Authorization": "Bearer invalid_token"}
                
                # Mock decode function
                with patch('app.security.jwt_utils.decode_access_token') as mock_decode:
                    mock_decode.return_value = None  # Invalid token
                    
                    # Mock jsonify
                    with patch('app.security.jwt_utils.jsonify') as mock_jsonify:
                        mock_jsonify.return_value = {"error": "Invalid or expired token"}
                        
                        # Create a test function
                        @token_required
                        def test_function():
                            return "success"
                        
                        # Call the decorated function
                        result = test_function()
                        
                        # Should return error response
                        assert result is not None
                        mock_jsonify.assert_called_with({"error": "Invalid or expired token"})
    
    def test_token_required_with_parameters(self):
        """Test token validation with function parameters"""
        app = Flask(__name__)
        
        with app.test_request_context():
            # Mock request headers
            with patch('app.security.jwt_utils.request') as mock_request:
                mock_request.headers = {"Authorization": "Bearer test_token"}
                
                # Mock decode function
                with patch('app.security.jwt_utils.decode_access_token') as mock_decode:
                    mock_decode.return_value = {"user_id": 1}
                    
                    # Mock Flask g
                    with patch('app.security.jwt_utils.g') as mock_g:
                        # Create a test function with parameters
                        @token_required
                        def test_function(param1, param2):
                            return f"success: {param1}, {param2}"
                        
                        # Call the decorated function
                        result = test_function("value1", "value2")
                        
                        assert result == "success: value1, value2"
                        assert mock_g.user_id == 1
    
    def test_token_required_with_kwargs(self):
        """Test token validation with keyword arguments"""
        app = Flask(__name__)
        
        with app.test_request_context():
            # Mock request headers
            with patch('app.security.jwt_utils.request') as mock_request:
                mock_request.headers = {"Authorization": "Bearer test_token"}
                
                # Mock decode function
                with patch('app.security.jwt_utils.decode_access_token') as mock_decode:
                    mock_decode.return_value = {"user_id": 1}
                    
                    # Mock Flask g
                    with patch('app.security.jwt_utils.g') as mock_g:
                        # Create a test function with kwargs
                        @token_required
                        def test_function(**kwargs):
                            return f"success: {kwargs}"
                        
                        # Call the decorated function
                        result = test_function(key1="value1", key2="value2")
                        
                        assert "success:" in result
                        assert mock_g.user_id == 1 