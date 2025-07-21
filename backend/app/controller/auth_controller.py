from flask import Blueprint, request, jsonify
from app.service.auth_service import AuthService
from app.exceptions import ValidationError 
from app.security.jwt_utils import create_access_token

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


