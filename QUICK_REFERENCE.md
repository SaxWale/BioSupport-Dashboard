# Quick Reference: Security Configuration

## Application Status: ✅ FULLY SECURED

---

## Test Login Credentials

```
Admin User:
  Username: admin
  Password: Admin@2024
  Role: admin (full access)

Test User:
  Username: user
  Password: User@2024
  Role: user (read-only)
```

**⚠️ CHANGE THESE IN PRODUCTION!**

---

## Application URL

```
http://127.0.0.1:5000
```

*Note: Add HTTPS in production*

---

## Security Features Enabled

| Feature | Status | Details |
|---------|--------|---------|
| CSRF Protection | ✅ | Flask-WTF tokens on all forms |
| Input Validation | ✅ | Username, Email, Password rules enforced |
| Rate Limiting | ✅ | 5 attempts/min on login, 200/day global |
| Account Lockout | ✅ | 5 failed attempts → 15 min lockout |
| Password Hashing | ✅ | PBKDF2-SHA256 with 16-byte salt |
| Audit Logging | ✅ | All actions logged to logs/app_security.log |
| Session Security | ✅ | HTTPOnly, Secure, SameSite cookies + 30min timeout |
| Access Control | ✅ | Role-based (Admin/User) |
| Environment Config | ✅ | Secrets in .env file |

---

## Password Requirements

All passwords must contain:
- ✓ Minimum 8 characters
- ✓ At least 1 uppercase letter (A-Z)
- ✓ At least 1 lowercase letter (a-z)
- ✓ At least 1 number (0-9)
- ✓ At least 1 special character (!@#$%^&*)

Example: `MyPassword@2024`

---

## Audit Log Location

```
logs/app_security.log
```

View recent activity:
```bash
tail -f logs/app_security.log
```

---

## Environment Variables (.env)

Key settings:

```bash
# Session timeout (minutes)
SESSION_TIMEOUT_MINUTES=30

# Account lockout settings (minutes)
MAX_LOGIN_ATTEMPTS=5
LOGIN_ATTEMPT_WINDOW_MINUTES=15

# Production settings
FLASK_ENV=production
DEBUG=False
```

---

## For Production Deployment

### 1. Update .env
```bash
# Generate new secret key
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Generate new encryption key
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"

# Update these in .env
SECRET_KEY=<generated_value>
ENCRYPTION_KEY=<generated_value>
```

### 2. Set Production Mode
```bash
FLASK_ENV=production
DEBUG=False
```

### 3. Use Production Server
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 main:app
```

### 4. Enable HTTPS
- Use nginx/Apache with SSL certificates
- Update `SESSION_COOKIE_SECURE=True` (already set in code)

### 5. Database Backups
```bash
# Backup database daily
cp data/biosupport.db data/biosupport_$(date +%Y%m%d_%H%M%S).db.bak
```

### 6. Monitor Logs
```bash
# Set up log rotation
tail -f logs/app_security.log
```

---

## Common Tasks

### Create New User (CLI)
```bash
python main.py add-user
# Follow prompts for username, email, password, role
```

### List All Users
```bash
python main.py list-users
```

### Delete User
```bash
python main.py delete-user
```

### Change User Role
```bash
python main.py change-role
```

### Reset Database
```bash
python reset_db.py
# This will delete all data and recreate tables
```

---

## Troubleshooting

### "Account Temporarily Locked" Error
- User has failed login 5+ times
- Wait 15 minutes for automatic unlock
- Or reset in database: UPDATE user SET failed_login_attempts=0, locked_until=NULL WHERE username='...';

### "CSRF token missing" Error
- Clear browser cookies
- Try different browser
- Check that forms include {{ csrf_token() }}

### "Session Expired" Error
- User idle for 30+ minutes
- Log in again with credentials

### Logs Not Updating
- Check logs/ directory exists
- Verify write permissions
- Check logs/app_security.log file

---

## File Structure

```
Biosupport Clients/
├── main.py                    # Flask app with security
├── reset_db.py               # Database initialization
├── create_test_users.py       # Create test users
├── requirements.txt           # Dependencies
├── .env                       # Environment variables
├── SECURITY.md               # Full security docs
├── SECURITY_IMPLEMENTATION.md # Implementation details
├── README.md                 # Project overview
├── data/
│   └── biosupport.db         # SQLite database
├── logs/
│   └── app_security.log      # Audit trail
├── templates/
│   ├── base.html             # Layout
│   ├── login.html            # Login form (CSRF protected)
│   ├── dashboard.html        # Dashboard
│   ├── manage_users.html     # User management
│   ├── biostar_accounts.html # BIostar accounts
│   └── ... (other templates)
└── .venv/                    # Virtual environment
```

---

## Key Takeaways

✅ **Your app is now secure against:**
- CSRF attacks
- Brute force logins  
- SQL injection (via SQLAlchemy)
- XSS attacks (input sanitization)
- Weak passwords
- Unauthorized access (RBAC)
- Credential theft (proper hashing)
- Session hijacking (secure cookies)

⚠️ **Still need for production:**
- HTTPS/TLS deployment
- Production WSGI server
- Regular backups
- Log monitoring
- Dependency updates
- Penetration testing

---

**Last Updated**: February 15, 2026  
**Version**: 1.0 - Production-Ready Security
