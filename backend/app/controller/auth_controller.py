from flask import Blueprint, request, jsonify
from app.service.auth_service import AuthService
from app.exceptions import ValidationError 
from app.security.jwt_utils import create_access_token
from flask import g
from app.security.jwt_utils import token_required

auth_bp = Blueprint('auth', __name__)
auth_service = AuthService()

# API: Sign up
@auth_bp.route('/signup', methods=['POST'])
def sign_up():
    data = request.json or {}
    email = data.get('email')
    username = data.get('username')
    password = data.get('password')
    confirm_password = data.get('confirm_password')

    result = auth_service.sign_up(email, username, password, confirm_password)
    return jsonify(result), 201

# API: Log in
@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.json or {}
    email = data.get('email')
    password = data.get('password')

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

@auth_bp.route('/change-password', methods=['POST'])
@token_required
def change_password():
    data = request.json or {}
    current_password = data.get('currentPassword')
    new_password = data.get('newPassword')
    confirm_password = data.get('confirmPassword')

    if not current_password or not new_password or not confirm_password:
        return jsonify({'error': 'All password fields are required'}), 400
    if new_password != confirm_password:
        return jsonify({'error': 'New passwords do not match'}), 400
    if len(new_password) < 6:
        return jsonify({'error': 'New password must be at least 6 characters'}), 400

    user_id = g.user_id
    from app.data_access.user_repository import UserRepository
    repo = UserRepository()
    user = repo.find_by_id(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    from app.security.password_utils import verify_password, hash_password
    if not verify_password(current_password, user.hashed_password):
        return jsonify({'error': 'Current password is incorrect'}), 400
    user.hashed_password = hash_password(new_password)
    repo.update_user(user)
    return jsonify({'message': 'Password updated successfully!'})


