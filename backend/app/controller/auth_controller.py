from flask import Blueprint, request, jsonify
from app.service.auth_service import AuthService
from app.exceptions import ValidationError 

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
    return jsonify(result), 200


