# security/password_utils.py
from werkzeug.security import generate_password_hash, check_password_hash
import re

# user password
def hash_password(password):
    return generate_password_hash(password, method='pbkdf2:sha256')

def verify_password(password, hashed):
    return check_password_hash(hashed, password)

def is_valid_email(email):
    email_regex = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return re.match(email_regex, email) is not None