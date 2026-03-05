# Security Implementation Guide

## Security Features Implemented

### 1. **Environment Variables & Configuration**
- All sensitive configuration moved to `.env` file
- Never commit `.env` to version control
- Use strong random SECRET_KEY in production

### 2. **CSRF Protection**
- Flask-WTF CSRF tokens on all forms
- Tokens validate on form submission
- Prevents Cross-Site Request Forgery attacks

### 3. **Input Validation & Sanitization**
- Username: 3-80 characters, alphanumeric + underscore/hyphen only
- Email: RFC-compliant email format validation
- Password: Minimum 8 characters with:
  - At least one uppercase letter
  - At least one lowercase letter
  - At least one number
  - At least one special character (!@#$%^&*)
- All inputs sanitized to prevent XSS attacks

### 4. **Rate Limiting**
- Login endpoint: 5 attempts per minute (limit on `/login`)
- Global limits: 200 per day, 50 per hour
- Prevents brute force attacks

### 5. **Account Lockout**
- Tracks failed login attempts
- Accounts lock after 5 failed attempts
- Lockout duration: 15 minutes
- Automatic unlock after timeout

### 6. **Password Security**
- Passwords hashed using PBKDF2-SHA256 with 16-byte salt
- One-way hashing - passwords never stored in plain text
- Never displayed in forms or logs

### 7. **Session Security**
- `SESSION_COOKIE_SECURE = True` (HTTPS-only)
- `SESSION_COOKIE_HTTPONLY = True` (No JavaScript access)
- `SESSION_COOKIE_SAMESITE = 'Lax'` (CSRF protection)
- Session timeout: 30 minutes (configurable via `.env`)
- Sessions validated on every protected route

### 8. **Audit Logging**
- All sensitive actions logged (login, user creation/deletion, account changes)
- Logs include:
  - User ID
  - Action type
  - Resource accessed
  - IP address
  - Timestamp
- Logs stored in `logs/app_security.log`

### 9. **Access Control**
- Role-based access control (Admin vs User)
- All admin routes protected with `@admin_required`
- All protected routes check session validity
- Unauthorized access logged as security event

### 10. **Error Handling**
- Custom error pages (404, 500)
- No sensitive information in error messages
- Security-first error responses

## Configuration (.env file)

```
SECRET_KEY=your-super-secret-key-change-this-in-production
FLASK_ENV=production
DEBUG=False
SESSION_TIMEOUT_MINUTES=30
MAX_LOGIN_ATTEMPTS=5
LOGIN_ATTEMPT_WINDOW_MINUTES=15
ENCRYPTION_KEY=your-encryption-key-here
DATABASE_URL=sqlite:///data/biosupport.db
```

## Generating Required Keys

### Secret Key (Flask)
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### Encryption Key (for credential encryption)
```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

## Before Production Deployment

1. **Change SECRET_KEY** in `.env` to a strong random value
2. **Generate and set ENCRYPTION_KEY** in `.env`
3. **Enable HTTPS/TLS** (update `SESSION_COOKIE_SECURE = True` requires HTTPS)
4. **Use production WSGI server** (e.g., Gunicorn, not Flask dev server)
5. **Set DEBUG=False** in `.env`
6. **Backup database regularly**
7. **Monitor logs** in `logs/app_security.log` regularly
8. **Review audit trail** periodically
9. **Update dependencies** regularly for security patches

## Security Best Practices

- **Never store sensitive data in code** - Use environment variables
- **Always use HTTPS in production** - Encrypt data in transit
- **Regular backups** - Protect against data loss
- **Keep dependencies updated** - Security patches are critical
- **Monitor audit logs** - Detect suspicious activity early
- **Use strong passwords** - Enforce complexity requirements (already implemented)
- **Principle of least privilege** - Only admin users can modify accounts
- **Password policies** - Change default credentials immediately

## Troubleshooting

### "CSRF token missing" Error
- Ensure `{{ csrf_token() }}` is in all forms
- Check that Flask-WTF is properly installed

### Account Locked After Multiple Failures
- User must wait 15 minutes (configurable)
- Or admin can manually reset `failed_login_attempts` and `locked_until` fields

### Session Timeout
- User idle for 30 minutes = automatic logout
- Increase timeout via `SESSION_TIMEOUT_MINUTES` in `.env` (not recommended)
- User must log in again

### Audit Log Not Updating
- Check `logs/` directory exists and is writable
- Verify logging configuration in `main.py`
- Check `logs/app_security.log` for errors

## Security Headers to Consider

For production, consider adding these headers via a reverse proxy (Nginx, Apache):
- `X-Content-Type-Options: nosniff` - Prevent MIME sniffing
- `X-Frame-Options: DENY` - Prevent clickjacking
- `X-XSS-Protection: 1; mode=block` - Enable XSS protection
- `Strict-Transport-Security: max-age=31536000` - Force HTTPS

## Database Security

- SQLite is local-only by default
- For multi-server deployment, migrate to PostgreSQL/MySQL
- Always encrypt database backups
- Restrict file permissions on database file

## Compliance Considerations

This implementation supports:
- **OWASP Top 10** protection against most common vulnerabilities
- **GDPR** requirements (audit logs, data protection)
- **SOC 2** security controls (logging, access control)
- **PCI DSS** password requirements

---

**Last Updated:** February 15, 2026
