# 📧 Testing Reminder Email Feature with curl

This guide shows you how to test the reminder email feature using curl commands.

## 🔐 Step 1: Get Authentication Token

First, you need to login to get an access token:

```bash
curl -X POST http://localhost:5020/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test1@example.com",
    "password": "password123"
  }'
```

**Expected Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "message": "Login successful"
}
```

**Save the token for later use:**
```bash
TOKEN="your_access_token_here"
```

## 📋 Step 2: Get Available Invoices

Get a list of your invoices to find an invoice number:

```bash
curl -X GET http://localhost:5020/invoice/history \
  -H "Authorization: Bearer $TOKEN"
```

**Look for an invoice number in the response.**

## 📧 Step 3: Test Basic Reminder Email

Send a reminder email using the default template:

```bash
curl -X POST http://localhost:5020/invoice/send-reminder/INVOICE-001 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{}'
```

**Expected Response:**
```json
{
  "success": true,
  "message": "Reminder email sent successfully to customer@example.com",
  "data": {
    "invoice_number": "INVOICE-001",
    "original_customer_email": "customer@example.com",
    "email_used": "customer@example.com",
    "customer_name": "John Doe",
    "amount": "100.00",
    "custom_email_used": false
  }
}
```

## 📧 Step 4: Test Custom Email Address

Send a reminder to a custom email address:

```bash
curl -X POST http://localhost:5020/invoice/send-reminder/INVOICE-001 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "custom_email": "custom@example.com"
  }'
```

## 📧 Step 5: Test Custom Email Content

Send a reminder with custom subject and body:

```bash
curl -X POST http://localhost:5020/invoice/send-reminder/INVOICE-001 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "custom_content": {
      "subject": "Urgent: Payment Overdue for Invoice #INVOICE-001",
      "body": "Dear Customer,\n\nThis is an urgent reminder that payment for invoice INVOICE-001 is overdue.\n\nPlease process payment immediately.\n\nBest regards,\nYour Company"
    }
  }'
```

## 📧 Step 6: Test Custom Email + Custom Content

Combine custom email address with custom content:

```bash
curl -X POST http://localhost:5020/invoice/send-reminder/INVOICE-001 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "custom_email": "manager@example.com",
    "custom_content": {
      "subject": "Payment Reminder - Invoice #INVOICE-001",
      "body": "Hi there,\n\nJust a friendly reminder about the outstanding payment.\n\nInvoice: INVOICE-001\nAmount: $100.00\n\nPlease let us know if you have any questions.\n\nThanks!"
    }
  }'
```

## 📋 Step 7: Get Reminder Data (Optional)

Get the default reminder template data for an invoice:

```bash
curl -X GET http://localhost:5020/invoice/get-reminder-data/INVOICE-001 \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Response:**
```json
{
  "success": true,
  "data": {
    "invoice_number": "INVOICE-001",
    "customer_name": "John Doe",
    "customer_email": "customer@example.com",
    "sender_name": "Your Company",
    "total_amount": "100.00",
    "default_template": {
      "subject": "Friendly Reminder: Payment Due for Invoice #INVOICE-001",
      "body": "Hi John Doe,\n\nWe hope you're doing well!\n\nThis is a gentle reminder that payment for the following invoice is still pending:\n\nInvoice Details:\nInvoice Number: INVOICE-001\nIssued By: Your Company\nAmount: $100.00 AUD\n\nPlease process the payment at your earliest convenience.\n\nThank you for your business!\n\nBest regards,\nYour Company"
    }
  }
}
```

## 🧪 Complete Test Script

Here's a complete test script you can run:

```bash
#!/bin/bash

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
    exit 1
fi

echo "✅ Login successful"
echo "Token: ${TOKEN:0:20}..."

# Step 2: Get invoices
echo "📋 Getting invoices..."
INVOICES=$(curl -s -X GET http://localhost:5020/invoice/history \
  -H "Authorization: Bearer $TOKEN")

echo "📄 Available invoices:"
echo $INVOICES | grep -o '"invoice_number":"[^"]*"' | head -3

# Step 3: Test basic reminder
echo "📧 Testing basic reminder..."
curl -s -X POST http://localhost:5020/invoice/send-reminder/INVOICE-001 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{}'

echo ""
echo "✅ Reminder test completed!"
```

## 🚨 Error Handling

### Invalid Invoice Number
```bash
curl -X POST http://localhost:5020/invoice/send-reminder/INVALID-001 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{}'
```

**Expected Response:**
```json
{
  "error": "Invoice not found"
}
```

### Invalid Custom Email
```bash
curl -X POST http://localhost:5020/invoice/send-reminder/INVOICE-001 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "custom_email": "invalid-email"
  }'
```

**Expected Response:**
```json
{
  "error": "Invalid custom email format"
}
```

### Missing Authentication
```bash
curl -X POST http://localhost:5020/invoice/send-reminder/INVOICE-001 \
  -H "Content-Type: application/json" \
  -d '{}'
```

**Expected Response:**
```json
{
  "error": "Token is missing"
}
```

## 📧 Email Content Examples

### Default Reminder Email
- **Subject:** "Friendly Reminder: Payment Due for Invoice #[number]"
- **Body:** Professional reminder with invoice details

### Custom Reminder Email
- **Subject:** Custom subject line
- **Body:** Custom message content
- **Recipient:** Custom email address (optional)

## 🔍 Monitoring

Check the backend logs for email sending details:
```bash
tail -f backend/email_notifications.log
```

## 📝 Notes

1. **Invoice Number:** Use the actual invoice number from your database
2. **Authentication:** Always include the Bearer token
3. **Email Addresses:** Use valid email formats
4. **Custom Content:** Both subject and body are optional
5. **SMTP Configuration:** Ensure your `.env` file has email credentials

## 🎯 Quick Test

For a quick test with a real invoice number:

```bash
# 1. Login
TOKEN=$(curl -s -X POST http://localhost:5020/login \
  -H "Content-Type: application/json" \
  -d '{"email": "test1@example.com", "password": "password123"}' | \
  grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

# 2. Send reminder (replace INVOICE-001 with real invoice number)
curl -X POST http://localhost:5020/invoice/send-reminder/INVOICE-001 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{}'
``` 