#!/bin/bash

echo "📧 Testing Reminder Email Feature"
echo "=================================="

# Step 1: Login and get token
echo "🔐 Logging in..."
LOGIN_RESPONSE=$(curl -s -X POST http://localhost:5020/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test1@example.com",
    "password": "password123"
  }')

TOKEN=$(echo $LOGIN_RESPONSE | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

if [ -z "$TOKEN" ]; then
    echo "❌ Login failed"
    echo "Response: $LOGIN_RESPONSE"
    exit 1
fi

echo "✅ Login successful"
echo "Token: ${TOKEN:0:20}..."

# Step 2: Get invoices
echo ""
echo "📋 Getting invoices..."
INVOICES=$(curl -s -X GET http://localhost:5020/invoice/history \
  -H "Authorization: Bearer $TOKEN")

echo "📄 Available invoices:"
echo $INVOICES | grep -o '"invoice_number":"[^"]*"' | head -5

# Step 3: Test basic reminder
echo ""
echo "📧 Testing basic reminder..."
REMINDER_RESPONSE=$(curl -s -X POST http://localhost:5020/invoice/send-reminder/INVOICE-001 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{}')

echo "Response: $REMINDER_RESPONSE"

# Step 4: Test custom email
echo ""
echo "📧 Testing custom email..."
CUSTOM_RESPONSE=$(curl -s -X POST http://localhost:5020/invoice/send-reminder/INVOICE-001 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "custom_email": "test@example.com"
  }')

echo "Response: $CUSTOM_RESPONSE"

# Step 5: Test custom content
echo ""
echo "📧 Testing custom content..."
CONTENT_RESPONSE=$(curl -s -X POST http://localhost:5020/invoice/send-reminder/INVOICE-001 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "custom_content": {
      "subject": "Test Reminder - Invoice #INVOICE-001",
      "body": "This is a test reminder email.\n\nInvoice: INVOICE-001\nAmount: $100.00\n\nThank you!"
    }
  }')

echo "Response: $CONTENT_RESPONSE"

echo ""
echo "✅ Reminder test completed!"
echo "📧 Check your email inbox and backend logs for results" 