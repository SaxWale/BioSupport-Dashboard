Biosupport Clients — Local setup and portability
===============================================

Quick goal
----------
Make the app easy to move between PCs: create a virtual environment, install `requirements.txt`, copy `.env.example` to `.env`, initialize the database, create an admin, and run.

Prerequisites
-------------
- Python 3.10+ installed and available on PATH
- Git (optional) to clone the repo

Files added to help portability
------------------------------
- `.env.example` — copy to `.env` and edit values before running.
- `run_local.ps1` — PowerShell helper to set up a `.venv`, install deps, init DB, create admin, and launch the app (Windows).
- `run_local.sh` — POSIX shell helper for Linux/macOS with the same flow.

Windows (PowerShell) quickstart
-------------------------------
Open PowerShell in the project folder and run:

```powershell
# create venv, install requirements, initialize DB and create admin, then start server
.\run_local.ps1
```

If you prefer to run steps manually:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\python.exe main.py init-db
.\.venv\Scripts\python.exe create_admin.py
.\.venv\Scripts\python.exe main.py
```

Linux / macOS quickstart
------------------------
Run the helper script:

```bash
./run_local.sh
```

Or run manually:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
[ -f .env ] || cp .env.example .env
python main.py init-db
python create_admin.py
python main.py
```

Notes
-----
- The app uses a local SQLite DB in `data/biosupport.db` by default. `main.py` will call `db.create_all()` on startup.
- Keep `SECRET_KEY` and `ENCRYPTION_KEY` safe in production.
- The import endpoints require CSRF tokens when used from the browser. For scripted uploads use the GET → extract token → POST flow described in the code comments in this repo.

If you want, I can also:
- Add a single `bootstrap` script that packages the `.venv` or builds a wheel, or
- Create an API-key protected import endpoint for automated imports.
# Biosupport Clients Web App

A Flask-based web application with user authentication, role-based access control, and SQLite database for managing information entries.

## Features

- **User Authentication**: Login system with password hashing (PBKDF2-SHA256)
- **Role-Based Access Control**: 
  - **Admin**: Full access to create, edit, and delete account entries; manage users, reset passwords
  - **Users**: View-only access to account information
- **User Management**: Web-based admin panel to create, edit, and delete users
- **Password Management**: Admin can reset user passwords securely
- **Four Account Categories**: 
  - BioStar Accounts (19 fields)
  - ZK Biosecurity Accounts (19 fields)
  - HIKAM Vision Accounts (19 fields)
  - ZK CV Accounts (19 fields)
- **SQLite Database**: Stores user credentials, roles, and all account information
- **Audit Logging**: Tracks all user management and data operations
- **Responsive UI**: Bootstrap 5 for clean, modern interface
- **Security**: CSRF protection, input validation, rate limiting, account lockout

## Project Structure

```
Biosupport Clients/
├── main.py                      # Main Flask application
├── requirements.txt             # Python dependencies
├── biosupport.db               # SQLite database (auto-created)
├── templates/
│   ├── base.html               # Base template with navigation
│   ├── login.html              # Login page
│   ├── register.html           # Registration page
│   ├── dashboard.html          # Main dashboard
│   ├── add_information.html    # Add information (admin only)
│   ├── edit_information.html   # Edit information (admin only)
│   ├── manage_users.html       # User management (admin only)
│   ├── edit_user.html          # Edit user details (admin only)
│   └── error.html              # Error pages
```

## Installation

1. **Clone or navigate to the project folder**
   ```
   cd "f:\swart harddrive\code\Biosupport Clients"
   ```

2. **Create a virtual environment** (optional but recommended)
   ```
   python -m venv venv
   venv\Scripts\activate  # On Windows
   ```

3. **Install dependencies**
   ```
   pip install -r requirements.txt
   ```

## Running the Application

1. **Run the Flask app**
   ```
   python main.py
   ```

2. **Open in your browser**
   Navigate to `http://localhost:5000`

## First Time Setup

1. **Register a new account** - Create your first user account
2. **Convert to Admin** - Edit the database or use a Python shell:
   ```python
   from main import app, db, User
   
   with app.app_context():
       user = User.query.filter_by(username='your_username').first()
       if user:
           user.role = 'admin'
           db.session.commit()
           print("User promoted to admin")
   ```

## Usage

### For Admin Users
- **Dashboard**: View all information entries
- **Add Information**: Create new information entries
- **Edit/Delete**: Modify or remove existing entries
- **Manage Users**: View, edit roles, or delete users

### For Regular Users
- **Dashboard**: View all information entries (read-only)
- Cannot edit or delete information

## Default Routes

- `/` - Home (redirects to login or dashboard)
- `/login` - Login page
- `/dashboard` - Main dashboard (requires login)
- `/users` - Manage users (admin only)
- `/add-user` - Create new user (admin only)
- `/edit-user/<id>` - Edit user and reset password (admin only)
- `/delete-user/<id>` - Delete user (admin only)
- `/logout` - Logout
- Account management routes for 4 account categories (add, edit, delete, view)
- `/information` - View all information entries

## User Management (New Feature)

### Creating Users
As an admin, go to **Manage Users** and click the **"Add User"** button to:
- Create new user accounts with username, email, and password
- Assign roles (User = read-only, Admin = full access)
- Password must meet security requirements (8+ chars, uppercase, lowercase, number, special)

### Managing Users
- **Edit User**: Update username, email, role, or reset password
- **Delete User**: Remove user accounts (cannot delete yourself)
- All actions are logged to audit trail

For detailed user management instructions, see **USER_MANAGEMENT_GUIDE.md**.

## Default Routes

## Database Models

### User Model
- `id` (Integer, Primary Key)
- `username` (String, Unique)
- `email` (String, Unique)
- `password` (String - Hashed)
- `role` (String - 'admin' or 'user')
- `created_at` (DateTime)

### Information Model
- `id` (Integer, Primary Key)
- `title` (String)
- `description` (Text)
- `created_by` (Foreign Key to User)
- `created_at` (DateTime)
- `updated_at` (DateTime)

## Security Notes

1. **Change the SECRET_KEY**: Update `app.config['SECRET_KEY']` in main.py with a secure random key
2. **Use HTTPS in production**: Deploy with proper SSL/TLS certificates
3. **Environment Variables**: Sensitive configuration stored in .env file
4. **Password Security**: All passwords hashed using PBKDF2-SHA256 with 16-byte salt
5. **CSRF Protection**: All forms protected against Cross-Site Request Forgery
6. **Input Validation**: All user inputs sanitized and validated
7. **Rate Limiting**: Login attempts limited to 5 per minute
8. **Account Lockout**: Account locked for 15 minutes after 5 failed login attempts
9. **Audit Logging**: All user management actions logged to logs/app_security.log
10. **Session Timeout**: Sessions expire after 30 minutes of inactivity

## Documentation Files

- **USER_MANAGEMENT_GUIDE.md** - Comprehensive guide to user management features
- **USER_MANAGEMENT_QUICK_REFERENCE.md** - Quick reference card
- **USER_MANAGEMENT_WALKTHROUGH.md** - Step-by-step walkthrough with examples
- **SECURITY.md** - Security audit and recommendations
- **SECURITY_IMPLEMENTATION.md** - Details of security features implemented
- **IMPLEMENTATION_SUMMARY.md** - What was added in this version

## Future Enhancements

- Multi-user audit trail visualization
- Advanced user role permissions
- Data export functionality (CSV/PDF)
- Search and filter capabilities
- Bulk user operations
- Two-factor authentication
- OAuth integration
