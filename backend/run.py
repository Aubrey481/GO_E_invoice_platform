from flask import Flask, jsonify
from app.controller.auth_controller import auth_bp
from app.controller.invoice_controller import invoice_bp
from app.database import Base, engine
from app.exceptions import AppError
from flask_cors import CORS
from dotenv import load_dotenv
from app.service.auto_refresh_service import auto_refresh_service
import traceback

# Import models to ensure they are registered with SQLAlchemy
from app.models.user_model import User
from app.models.invoice_message_model import InvoiceMessage

# Load environment variables
load_dotenv()


app = Flask(__name__)
app.secret_key = 'super-secret-key-2024'  # Added for session support
# CORS(app)我改了一下
CORS(app, supports_credentials=True, origins=["http://localhost:5173", "http://127.0.0.1:5173"])
app.register_blueprint(auth_bp)
app.register_blueprint(invoice_bp, url_prefix='/invoice')

# Create DB tables
with app.app_context():
    Base.metadata.create_all(bind=engine)

# error handle
@app.errorhandler(AppError)
def handle_app_error(e):
    response = {
        "error": {
            "type": e.error_type,
            "message": e.message
        }
    }#
    
    return jsonify(response), e.status_code

if __name__ == '__main__':
    # Start the auto-refresh service automatically
    print("🔄 Starting auto-refresh service...")
    auto_refresh_service.start_auto_refresh()
    print("✅ Auto-refresh service started successfully")
    print("📧 Email notifications will be sent when invoices are paid")
    print("⏰ Refresh interval: 5 minutes")
    print("=" * 60)
    
    try:
        app.run(host='0.0.0.0', port=5020, debug=True)
    except KeyboardInterrupt:
        print("\n🛑 Stopping auto-refresh service...")
        auto_refresh_service.stop_auto_refresh()
        print("✅ Auto-refresh service stopped")
    except Exception as e:
        print(f"❌ Error in Flask app: {e}")
        auto_refresh_service.stop_auto_refresh()
