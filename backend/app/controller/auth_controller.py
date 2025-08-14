from flask import Blueprint, request, jsonify
from app.service.auth_service import AuthService
from app.exceptions import ValidationError 
from app.utils.jwt_utils import create_access_token
from flask import g
from app.utils.jwt_utils import token_required
import re
from app.exceptions import PasswordTooShortError, InvalidEmailError, IncorrectPasswordOrEmailError
from app.data_access.user_repository import UserRepository
from app.utils.password_utils import verify_password, hash_password

auth_bp = Blueprint('auth', __name__)

def get_auth_service():
    return AuthService()

# API: Sign up
@auth_bp.route('/signup', methods=['POST'])
def sign_up():
    try:
        if not request.json:
            return jsonify({'error': 'Request data is required'}), 400
            
        data = request.json
        email = data.get('email')
        username = data.get('username')
        password = data.get('password')
        confirm_password = data.get('confirm_password')

        auth_service = get_auth_service()
        result = auth_service.sign_up(email, username, password, confirm_password)
        return jsonify(result), 201
    except (ValidationError, PasswordTooShortError, InvalidEmailError) as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': 'An unexpected error occurred'}), 500

# API: Log in
@auth_bp.route('/login', methods=['POST'])
def login():
    try:
        if not request.json:
            return jsonify({'error': 'Request data is required'}), 400
            
        data = request.json
        email = data.get('email')
        password = data.get('password')

        auth_service = get_auth_service()
        result = auth_service.login(email, password)
        if result.get('user_id'):
            access_token = create_access_token({"user_id": result['user_id']})
            return jsonify({
                "access_token": access_token,
                "user_id": result['user_id'],
                "email": result['email'],
                "username": result['username']
            }), 200
        return jsonify(result), 401
    except IncorrectPasswordOrEmailError as e:
        return jsonify({'error': str(e)}), 401
    except Exception as e:
        return jsonify({'error': 'An unexpected error occurred'}), 500

@auth_bp.route('/change-password', methods=['POST'])
@token_required
def change_password():
    """Change user password"""
    data = request.get_json()
    current_password = data.get('currentPassword')
    new_password = data.get('newPassword')
    confirm_password = data.get('confirmPassword')
    
    if not current_password or not new_password or not confirm_password:
        return jsonify({'error': 'All fields are required'}), 400
    if new_password != confirm_password:
        return jsonify({'error': 'New passwords do not match'}), 400
    if len(new_password) < 6:
        return jsonify({'error': 'New password must be at least 6 characters'}), 400

    user_id = g.user_id
    
    repo = UserRepository()
    user = repo.find_by_id(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    if not verify_password(current_password, user.hashed_password):
        return jsonify({'error': 'Current password is incorrect'}), 400
    user.hashed_password = hash_password(new_password)
    repo.update_user_object(user)
    return jsonify({'message': 'Password updated successfully!'})

@auth_bp.route('/notification-email', methods=['GET'])
@token_required
def get_notification_email():
    """Get user's notification email preference"""
    try:
        user_id = g.user_id
        
        repo = UserRepository()
        notification_email = repo.get_notification_email(user_id)
        
        return jsonify({
            'success': True,
            'data': {
                'notification_email': notification_email
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/notification-email', methods=['PUT'])
@token_required
def update_notification_email():
    """Update user's notification email preference"""
    try:
        user_id = g.user_id
        data = request.get_json() or {}
        notification_email = data.get('notification_email')
        
        if not notification_email:
            return jsonify({'error': 'Notification email is required'}), 400
        
        # Basic email validation
        email_regex = r"^[\w\.-]+@[\w\.-]+\.\w+$"
        if not re.match(email_regex, notification_email):
            return jsonify({'error': 'Invalid email format'}), 400
        
        
        repo = UserRepository()
        updated_user = repo.update_notification_email(user_id, notification_email)
        
        if updated_user:
            return jsonify({
                'success': True,
                'message': 'Notification email updated successfully',
                'data': {
                    'notification_email': updated_user.notification_email
                }
            })
        else:
            return jsonify({'error': 'User not found'}), 404
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/test-notification', methods=['POST'])
@token_required
def test_notification():
    """Send a test notification email"""
    try:
        user_id = g.user_id
        data = request.get_json() or {}
        notification_email = data.get('notification_email')
        
        if not notification_email:
            return jsonify({'error': 'Notification email is required'}), 400
        
        # Basic email validation
        email_regex = r"^[\w\.-]+@[\w\.-]+\.\w+$"
        if not re.match(email_regex, notification_email):
            return jsonify({'error': 'Invalid email format'}), 400
        
        # log the test notification
        print(f"📧 TEST NOTIFICATION: Would send to {notification_email}")
        print(f"   User ID: {user_id}")
        print(f"   Test Invoice: TEST-001")
        print(f"   Amount: $100.00")
        print("-" * 50)
        
        return jsonify({
            'success': True,
            'message': 'Test notification logged successfully (check backend console)',
            'data': {
                'notification_email': notification_email,
                'test_invoice': 'TEST-001',
                'amount': '$100.00'
            }
        })
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500


