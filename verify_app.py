#!/usr/bin/env python
"""Verify the application is working correctly."""

from main import app, db, User

print("Flask app imported successfully!")
print(f"App name: {app.name}")
print(f"Debug mode: {app.debug}")

with app.app_context():
    db.create_all()
    user_count = User.query.count()
    print(f"Database ready with {user_count} users")
    
    # Show test users
    admin = User.query.filter_by(username='admin').first()
    user = User.query.filter_by(username='user').first()
    
    if admin:
        print(f"  - admin ({admin.role.upper()})")
    if user:
        print(f"  - user ({user.role.upper()})")
    
    print("\nApplication is ready!")
    print("Start the app with: .\\venv\\Scripts\\python.exe main.py")
    print("Then open: http://localhost:5000")
