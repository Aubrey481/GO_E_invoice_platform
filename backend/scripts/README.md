# Database Scripts

This directory contains utility scripts for managing the database during development.

## Available Scripts

### 1. Test Users Setup Script (`setup_test_users.py`)

**Purpose**: Creates standard test users in the database for team development.

**When to Use**:
- Setting up a new development environment
- When you need consistent test accounts across the team
- After pulling the latest code and need test users

**How to Run**:
```bash
cd backend
python scripts/setup_test_users.py
```

**Creates these test users**:
- `test1@example.com` (testuser1)
- `test2@example.com` (testuser2) 
- `admin@example.com` (admin)
- `demo@example.com` (demo)

All users have password: `password123`

### 2. Password Update Script (`update_passwords.py`)

**Purpose**: Updates all existing user passwords to a standard password for team development.

**When to Use**:
- After pulling the latest code from Git
- When team members can't login to existing test accounts
- When you need to reset all passwords to a known value for development

**How to Run**:
```bash
cd backend
python scripts/update_passwords.py
```

## Quick Setup for New Team Members

When a new team member joins or pulls the latest code:

1. **First time setup** (if no users exist):
   ```bash
   cd backend
   python scripts/setup_test_users.py
   ```

2. **If users already exist but can't login**:
   ```bash
   cd backend
   python scripts/update_passwords.py
   ```

3. **Login with any test account**:
   - Email: `test1@example.com` (or any test user)
   - Password: `password123`

## Example Output

### Setup Test Users
```
============================================================
👥 TEST USERS SETUP SCRIPT FOR TEAM DEVELOPMENT
============================================================

This script will create test users in the database.
These users are intended for team development only.

Do you want to continue? (y/N): y

🔄 Setting up test users...

✅ Created user test1@example.com (ID: 1)
✅ Created user test2@example.com (ID: 2)
✅ Created user admin@example.com (ID: 3)
✅ Created user demo@example.com (ID: 4)

📊 Setup Summary:
   ✅ Created: 4 new users
   ⚠️  Existing: 0 users already existed

🔐 All test users can login with:
   Email: their email address
   Password: password123

📋 Test Users:
   - test1@example.com (testuser1)
   - test2@example.com (testuser2)
   - admin@example.com (admin)
   - demo@example.com (demo)

🎉 Test users setup completed successfully!
```

### Update Passwords
```
============================================================
🔐 PASSWORD UPDATE SCRIPT FOR TEAM DEVELOPMENT
============================================================

This script will update ALL user passwords in the database.
This is intended for team development only.

Do you want to continue? (y/N): y

Enter new password for all users (or press Enter for default 'password123'): 

🔄 Starting password update process...
📝 New password for all users: password123

👥 Found 3 users in the database:
  - test1@example.com (ID: 1)
  - test2@example.com (ID: 2)
  - admin@example.com (ID: 3)

✅ Successfully updated 3 user passwords!

📋 Updated users can now login with:
   Email: their registered email
   Password: password123

🔐 For production, each user should change their password after first login.

🎉 Password update completed successfully!
```

## Safety Features

- ✅ **Confirmation prompts** - Scripts ask for confirmation before proceeding
- ✅ **Custom password option** - You can specify a different password
- ✅ **Error handling** - Rollback on failure
- ✅ **Clear feedback** - Shows exactly what was updated
- ✅ **Duplicate handling** - Won't create duplicate users

## Important Notes

- ⚠️ **Development only** - These scripts are for team development, not production
- ⚠️ **All users affected** - Password update affects ALL users in the database
- ⚠️ **Backup recommended** - Consider backing up your database before running
- ⚠️ **Consistent passwords** - All test users use the same password for easy access

## Troubleshooting

If you encounter issues:

1. **No users found**: Run `setup_test_users.py` first to create test users
2. **Database connection error**: Ensure your database file exists and is accessible
3. **Import errors**: Make sure you're running from the `backend` directory
4. **Permission errors**: Ensure the scripts have execute permissions

## File Structure

```
backend/
├── scripts/
│   ├── README.md              # This file
│   ├── setup_test_users.py    # Create test users
│   └── update_passwords.py    # Update all passwords
└── data/
    └── e_invoice.db          # SQLite database file
``` 