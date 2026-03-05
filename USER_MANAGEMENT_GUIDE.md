# User Management Enhancement Guide

## Overview
Your Biosupport Clients application now has a complete web-based user management system. Admins can add new users, reset passwords, and manage user roles directly from the web interface.

## Features Implemented

### 1. Add User Page
**Route:** `/add-user` (Admin only)
**Access:** Manage Users → Click "Add User" button

**What you can do:**
- Create new user accounts with username, email, password, and role
- Password requirements are displayed on the form:
  - Minimum 8 characters
  - At least one uppercase letter (A-Z)
  - At least one lowercase letter (a-z)
  - At least one number (0-9)
  - At least one special character (!@#$%^&*)

**Validation:**
- Username: 3-80 characters, alphanumeric + underscore/hyphen
- Email: Must be valid email format
- Password: Must meet all requirements above
- Role: Choose between "User" (read-only) or "Admin" (full access)
- Duplicate usernames and emails are prevented

### 2. Manage Users Page
**Route:** `/users` (Admin only)
**Access:** Dashboard → Click "Manage Users" in sidebar

**Features:**
- View all users in a table with:
  - Username
  - Email address
  - Role (User or Admin badge)
  - Created date/time
  - Last login date/time
- **Add User button** - Top right, creates new users
- **Edit button** - Modify username, email, role, or reset password
- **Delete button** - Remove users (cannot delete yourself)

### 3. Edit User & Password Reset
**Route:** `/edit-user/<id>` (Admin only)
**Access:** Manage Users → Click "Edit" button next to a user

**What you can do:**
- Update username
- Update email address
- Change user role (User ↔ Admin)
- **Reset password** - Optional new password field:
  - Leave blank to keep existing password
  - Provide new password to reset it
  - Same validation as account creation applies

## Security Features

All user management features include:
- **CSRF Protection** - All forms have CSRF tokens
- **Input Validation** - All inputs sanitized and validated
- **Password Hashing** - Passwords stored with PBKDF2-SHA256 + salt
- **Audit Logging** - All user creation, updates, and deletions logged
- **Admin-Only Access** - Both pages require admin role
- **Self-Protection** - Cannot delete your own account

## How to Use

### Adding a New User
1. Log in as admin
2. Click "Manage Users" in sidebar
3. Click "Add User" button (top right)
4. Fill in the form:
   - Username (e.g., `john_doe`)
   - Email (e.g., `john@example.com`)
   - Password (must meet requirements)
   - Role (User or Admin)
5. Click "Create User"
6. You'll be redirected to the user list showing the new user

### Resetting a User's Password
1. Go to Manage Users page
2. Find the user and click "Edit"
3. Scroll to "Reset Password" section
4. Enter the new password
5. Click "Update User"
6. User can now login with the new password

### Changing User Role
1. Go to Manage Users page
2. Find the user and click "Edit"
3. Change the Role dropdown (User → Admin or Admin → User)
4. Click "Update User"

### Deleting a User
1. Go to Manage Users page
2. Find the user and click "Delete"
3. Confirm the deletion
4. User account is removed

## Test Users

By default, your app includes:
- **admin / Admin@2024** - Administrator account with full access
- **user / User@2024** - Regular user account (read-only access)

You can create additional users or modify these through the web interface.

## Database

All user data is stored in: `data/biosupport.db`

User table includes:
- ID (auto-increment)
- Username (unique, required)
- Email (unique, required)
- Password hash
- Role (user or admin)
- Created at timestamp
- Last login timestamp
- Failed login attempts (for account lockout)
- Locked until timestamp (for security)

## Audit Trail

All user management actions are logged to: `logs/app_security.log`

Logged events:
- USER_CREATED
- USER_UPDATED
- USER_DELETED
- User login attempts (success/failure)
- Account lockouts

## Error Handling

If you see errors like:
- **"Username already exists"** - Choose a different username
- **"Email already exists"** - Choose a different email
- **"Password does not meet requirements"** - Follow the requirements listed on the form
- **"You cannot delete your own account"** - Cannot delete yourself; ask another admin to delete your account

## Starting the App

To start the Flask app:
```
cd "F:\swart harddrive\code\Biosupport Clients"
.\.venv\Scripts\python.exe main.py
```

Then open your browser to: `http://localhost:5000`

## Security Notes

- Passwords are hashed using PBKDF2-SHA256 with 16-byte salt
- Sessions expire after 30 minutes of inactivity
- Failed login attempts trigger account lockout (5 attempts = 15 min lockout)
- All forms are CSRF-protected
- All user inputs are sanitized
- Audit logs track all admin actions

## Support

For any issues or questions about user management, check:
1. `SECURITY.md` - Overall security documentation
2. `logs/app_security.log` - Audit trail of actions
3. Console output when running the app
