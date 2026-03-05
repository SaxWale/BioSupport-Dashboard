# User Management Quick Reference

## Pages & URLs
| Feature | URL | Role Required | Action |
|---------|-----|---------------|--------|
| Add User Form | `/add-user` | Admin | Create new users |
| Manage Users | `/users` | Admin | View/Edit/Delete users |
| Edit User | `/edit-user/<id>` | Admin | Update user info or reset password |

## Add User Form Fields
| Field | Requirements | Example |
|-------|--------------|---------|
| Username | 3-80 chars, alphanumeric + `_-` | `john_doe`, `admin123` |
| Email | Valid email format | `user@example.com` |
| Password | 8+ chars, uppercase, lowercase, number, special | `SecurePass@123` |
| Role | User or Admin | User (default) or Admin |

## Password Requirements
When creating or resetting a password:
- ✓ Minimum 8 characters
- ✓ At least one uppercase (A-Z)
- ✓ At least one lowercase (a-z)
- ✓ At least one number (0-9)
- ✓ At least one special character (!@#$%^&*)

## Common Tasks

### Create New User
1. Dashboard → Manage Users
2. Click "Add User" (top right)
3. Fill form → Click "Create User"

### Reset User Password
1. Dashboard → Manage Users
2. Find user → Click "Edit"
3. Scroll to "Reset Password"
4. Enter new password → Click "Update User"

### Change User Role
1. Dashboard → Manage Users
2. Find user → Click "Edit"
3. Change Role dropdown
4. Click "Update User"

### Delete User
1. Dashboard → Manage Users
2. Find user → Click "Delete"
3. Confirm deletion

### View User List
1. Dashboard → Manage Users
2. See all users with roles, creation date, last login

## Default Test Users
- **Username:** admin | **Password:** Admin@2024 | **Role:** Admin
- **Username:** user | **Password:** User@2024 | **Role:** User

## Key Security Features
- ✓ CSRF protection on all forms
- ✓ Password hashing (PBKDF2-SHA256)
- ✓ Input validation & sanitization
- ✓ Admin-only access (role-based)
- ✓ Audit logging of all changes
- ✓ Account lockout (5 failed logins → 15 min lockout)
- ✓ Session timeout (30 minutes)

## Database
- Location: `data/biosupport.db`
- Users table: id, username, email, password_hash, role, created_at, last_login, etc.
- Audit log: `logs/app_security.log`

## Startup
```
cd "F:\swart harddrive\code\Biosupport Clients"
.\.venv\Scripts\python.exe main.py
```
Then open: `http://localhost:5000`
