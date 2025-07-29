# 📧 Email SMTP Configuration Guide

This guide will help you configure real email sending for the Go E-invoice system.

## 🚀 Quick Setup

### Step 1: Create `.env` file
Create a `.env` file in the `backend/` directory with the following content:

```bash
# PayPal API Configuration
PAYPAL_CLIENT_ID=your_paypal_client_id_here
PAYPAL_CLIENT_SECRET=your_paypal_client_secret_here

# Email SMTP Configuration
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
EMAIL_USERNAME=your-email@gmail.com
EMAIL_PASSWORD=your-app-password
```

## 📧 Email Provider Options

### Option 1: Gmail (Recommended for Testing)

**Advantages:**
- ✅ Easy to set up
- ✅ Reliable delivery
- ✅ Good for testing

**Setup Steps:**
1. **Enable 2-Factor Authentication** on your Google account
2. **Generate App Password:**
   - Go to Google Account settings
   - Security → 2-Step Verification → App passwords
   - Generate password for "Mail"
3. **Use the app password** in your `.env` file

**Configuration:**
```bash
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
EMAIL_USERNAME=your-email@gmail.com
EMAIL_PASSWORD=your-16-digit-app-password
```

### Option 2: Outlook/Hotmail

**Configuration:**
```bash
SMTP_SERVER=smtp-mail.outlook.com
SMTP_PORT=587
EMAIL_USERNAME=your-email@outlook.com
EMAIL_PASSWORD=your-password
```

### Option 3: Yahoo

**Setup Steps:**
1. Enable "Allow apps that use less secure sign in"
2. Or generate an app-specific password

**Configuration:**
```bash
SMTP_SERVER=smtp.mail.yahoo.com
SMTP_PORT=587
EMAIL_USERNAME=your-email@yahoo.com
EMAIL_PASSWORD=your-app-password
```

### Option 4: Custom SMTP Server

**Configuration:**
```bash
SMTP_SERVER=your-smtp-server.com
SMTP_PORT=587
EMAIL_USERNAME=your-email@domain.com
EMAIL_PASSWORD=your-password
```

## 🔧 Testing Your Configuration

### Step 1: Update your `.env` file
Replace the placeholder values with your actual email credentials.

### Step 2: Restart the backend server
```bash
# Stop the current server (Ctrl+C)
# Then restart
python run.py
```

### Step 3: Test email sending
Use the test email endpoint:
```bash
curl -X POST http://localhost:5020/invoice/test-email \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"notification_email": "test@example.com"}'
```

### Step 4: Check logs
Look for these log messages:
```
📧 PAYMENT CONFIRMATION EMAIL SENT:
   To: user@example.com
   Subject: Your invoice has been paid – Confirmation
```

## 🛠️ Troubleshooting

### Common Issues:

1. **"Authentication failed"**
   - Check your email/password
   - For Gmail: Use app password, not regular password
   - Enable 2FA if required

2. **"Connection refused"**
   - Check SMTP server and port
   - Verify firewall settings
   - Try different port (465 for SSL, 587 for TLS)

3. **"Email not received"**
   - Check spam folder
   - Verify recipient email address
   - Check SMTP server logs

### Debug Mode:
If you want to see detailed SMTP communication, add this to your `.env`:
```bash
DEBUG_SMTP=true
```

## 📋 Email Types Sent

### 1. Payment Confirmation Email
**Triggered when:** Invoice status changes to PAID
**Recipient:** User's notification email
**Subject:** "Your invoice has been paid – Confirmation"

### 2. Reminder Email
**Triggered when:** User manually sends reminder
**Recipient:** Customer email (from invoice data)
**Subject:** "Friendly Reminder: Payment Due for Invoice #[number]"

### 3. Test Email
**Triggered when:** User tests email functionality
**Recipient:** Specified email address
**Subject:** "Test Email - Go E-invoice"

## 🔒 Security Notes

1. **Never commit `.env` file** to version control
2. **Use app passwords** instead of regular passwords
3. **Enable 2FA** on your email account
4. **Use environment variables** in production

## 📊 Monitoring

Check email logs:
```bash
tail -f backend/email_notifications.log
```

Check auto-refresh logs:
```bash
tail -f backend/auto_refresh.log
```

## 🎯 Production Recommendations

For production deployment:

1. **Use a dedicated email service** like:
   - SendGrid
   - Mailgun
   - AWS SES
   - Postmark

2. **Set up proper DNS records** (SPF, DKIM, DMARC)

3. **Monitor email delivery rates**

4. **Use environment variables** for sensitive data

## 📞 Support

If you encounter issues:
1. Check the logs for error messages
2. Verify your email provider settings
3. Test with a simple email client first
4. Contact your email provider's support 