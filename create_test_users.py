#!/usr/bin/env python
"""Test user creation with security validation"""
import sys
sys.path.insert(0, '.')

from main import app, db, User

with app.app_context():
    # Create admin user
    admin = User(username='admin', email='admin@example.com', role='admin')
    admin.set_password('Admin@2024')
    
    db.session.add(admin)
    db.session.commit()
    
    # Create regular user
    user = User(username='user', email='user@example.com', role='user')
    user.set_password('User@2024')
    
    db.session.add(user)
    db.session.commit()
    
    print("✓ Admin user created: admin / Admin@2024")
    print("✓ Test user created: user / User@2024")
    print("\nUsers in database:")
    for u in User.query.all():
        print(f"  - {u.username} ({u.role})")
