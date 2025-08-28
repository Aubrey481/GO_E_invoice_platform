# E-Invoice System

A electronic invoice management system with PayPal integration, automated status tracking, and email notifications.

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 16+ (for frontend)
- Docker & Docker Compose
- PayPal Business Account (for invoice processing)

### Quick Setup (Docker)
```bash
# Clone the repository
git clone <your-repo-url>
cd e_invoice

# Create .env file in backend directory
FLASK_ENV=development
DATABASE_URL=sqlite:///e_invoice.db
JWT_SECRET_KEY=your-secure-jwt-secret-key-here
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
PAYPAL_CLIENT_ID=your-paypal-client-id
PAYPAL_CLIENT_SECRET=your-paypal-client-secret

SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password

# Start all services
docker-compose up -d --build

# Access the application
# Frontend: http://localhost:5173
# Backend: http://localhost:5020
```

### Manual Setup
```bash
# Backend setup
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python run.py

# Frontend setup (in another terminal)
cd frontend
npm install
npm run dev
```

## 🔧 Configuration

### Environment Variables
```bash
# Backend (.env)
FLASK_ENV=development
DATABASE_URL=sqlite:///e_invoice.db
# use python -c "import secrets; print('JWT_SECRET_KEY=' + secrets.token_urlsafe(64))" to generate JWT_SECRET_KEY
JWT_SECRET_KEY=your-secure-jwt-secret-key-here 
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30

# sign up a paypal account and login https://developer.paypal.com/dashboard/applications/sandbox to create a app then you can see your client id and secret
PAYPAL_CLIENT_ID=your-paypal-client-id
PAYPAL_CLIENT_SECRET=your-paypal-client-secret


SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```
## 📁 Project Structure

```
e_invoice/
├── backend/                 # Python Flask backend
│   ├── app/                # Application code
│   │   ├── controller/     # API endpoints
│   │   ├── service/        # Business logic
│   │   ├── data_access/    # Database operations
│   │   ├── models/         # Data models
│   │   └── utils/          # Utility functions
│   ├── tests/              # Test suite
│   ├── scripts/            # Database & utility scripts
│   └── requirements.txt    # Python dependencies
├── frontend/               # Vue.js frontend
│   ├── src/                # Source code
│   │   ├── views/          # Page components
│   │   ├── router/         # Navigation
│   │   ├── assets/         # Styles & images
│   │   ├── tests/          # Frontend tests
│   │   ├── App.vue         # Main app component
│   │   └── main.js         # Entry point
│   ├── public/             # Static assets
│   ├── package.json        # Node.js dependencies
│   ├── vite.config.js      # Build configuration
│   └── index.html          # HTML entry point
├── docker-compose.yml      # Multi-service orchestration
└── README.md              # This file
```

## 🏗️ Architecture

### Backend (Python Flask)
- **Framework**: Flask with SQLAlchemy ORM
- **Database**: SQLite (development) / PostgreSQL (production)
- **Authentication**: JWT-based with password hashing
- **External APIs**: PayPal Invoice API integration
- **Background Jobs**: Automated invoice status refresh

### Frontend (Vue.js)
- **Framework**: Vue.js 3 with Composition API
- **Build Tool**: Vite
- **Styling**: SCSS with responsive design
- **Testing**: Vitest
- **UI Components**: Element Plus + Naive UI

### Key Features
- **Invoice Management**: Create, send, track, and manage invoices
- **PayPal Integration**: Seamless payment processing
- **Automated Workflows**: Status tracking and notifications
- **Email System**: Payment confirmations and reminders
- **User Management**: Multi-user support with roles
- **Export Options**: PDF and XML invoice formats

## 🧪 Testing

### Running Tests
```bash
cd backend

# Run all tests with coverage (excluding E2E by default)
python run_tests.py --coverage

# Run specific test types
python run_tests.py --unit --coverage      # Unit tests with coverage
python run_tests.py --integration --coverage  # Integration tests with coverage
python run_tests.py --e2e                 # End-to-end tests

# Run specific test file
python run_tests.py --file test_auth_service.py

# Run all tests without coverage (excluding E2E)
python run_tests.py --all
```

### Test Coverage
- **Unit Tests**: 63.51% coverage
- **Integration Tests**: 47.72% coverage
- **Overall Coverage**: 66.53% coverage

### Test Categories
- **Unit Tests**: Individual component testing with mocked dependencies
- **Integration Tests**: Component interaction testing with real database
- **E2E Tests**: Complete system testing with real PayPal API

### Frontend test
```bash
cd frontend

# 1. Install dependencies
npm install

# 2. Run all tests
npm run test
```
## 📊 API Endpoints

### Authentication
- `POST /auth/signup` - User registration
- `POST /auth/login` - User login
- `POST /auth/change-password` - Password change
- `GET /auth/notification-email` - Get notification email
- `PUT /auth/notification-email` - Update notification email

### Invoices
- `POST /invoice/generate` - Create draft invoice
- `POST /invoice/export` - Export invoice (PDF/XML)
- `POST /invoice/preview` - Preview invoice
- `POST /invoice/send` - Send invoice via PayPal
- `GET /invoice/pending` - Get pending invoices
- `GET /invoice/history` - Get invoice history
- `PUT /invoice/status` - Update invoice status
- `POST /invoice/refresh` - Refresh invoice statuses

### Auto-refresh
- `POST /auto-refresh/start` - Start automated refresh
- `POST /auto-refresh/stop` - Stop automated refresh
- `GET /auto-refresh/status` - Get refresh status

## 🔒 Security Features

- **Password Hashing**: Werkzeug's pbkdf2:sha256 method with salt
- **JWT Authentication**: Secure token-based auth
- **Input Validation**: Comprehensive data validation


## 📧 Email System

### Supported Email Types
- **Payment Confirmations**: Sent when invoices are paid
- **Payment Reminders**: Automated reminders for overdue invoices
- **Test Emails**: User testing of email configuration

### Setup Steps:
1. **Enable 2-Factor Authentication** on your Google account
2. **Generate App Password:**
   - Go to Google Account settings
   - Security → 2-Step Verification → App passwords
   - Generate password for "Mail"
3. **Use the app password** in your `.env` file

### Email Configuration
```bash
# Required environment variables
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

## 🔄 Background Services

### Auto-Refresh Service
- **Purpose**: Automatically sync invoice statuses with PayPal
- **Frequency**: Configurable intervals (default: 5 minutes)
- **Features**: Error handling, retry logic, logging
- **Management**: Start/stop via API endpoints

### Notification Service
- **Payment Confirmations**: Automatic email when invoices are paid
- **Reminder System**: Scheduled reminders for overdue invoices
- **Status Updates**: Real-time status change notifications

## Troubleshooting

### Common Issues

#### PayPal API Issues
```bash
# Verify credentials
python -c "from app.service.invoice_service import PayPalAPI; print(PayPalAPI.get_access_token())"

# Check environment variables
echo $PAYPAL_CLIENT_ID
echo $PAYPAL_CLIENT_SECRET
```
**Use paypal sandbox business account below to create invoice, or the invoice can not be sent successfully.**
sample business account: sb-07jii44254460@business.example.com (supplier)
sample personal account: sb-043jdq44107539@personal.example.com (customer)
if you set your own cliend id and secrete in .env file, you can create these account in your own paypal sandbox.

#### Frontend Build Issues
```bash
# Clear node modules
cd frontend
rm -rf node_modules package-lock.json
npm install
```

#### Missing Dependencies
```bash

# update requirements.txt and reinstall
pip install -r requirements.txt
```

### Logs
```bash
# Backend logs
docker-compose logs backend

# Frontend logs
docker-compose logs frontend

# Database logs
docker-compose logs db
```

### Git Workflow
```bash
# Feature branch
git checkout -b feature/new-feature

# Development
# ... make changes ...

# Commit
git add .
git commit -m "feat: add new feature"

# Push and create PR
git push origin feature/new-feature
```

---

**GO E-Invoice Team**
