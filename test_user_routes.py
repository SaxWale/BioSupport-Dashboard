#!/usr/bin/env python
"""Test script to verify user management routes work correctly."""

from main import app, db, User
import json
import re

app.config['TESTING'] = True

def test_user_management():
    """Test adding and editing users."""
    with app.test_client() as client:
        
        # First, get the login page to extract CSRF token
        print("1. Getting login page for CSRF token...")
        response = client.get('/login')
        
        # Extract CSRF token from response (simple regex)
        csrf_token = re.search(r'name="csrf_token" value="([^"]+)"', response.data.decode())
        if not csrf_token:
            print("FAIL: Could not extract CSRF token")
            return
        csrf_token = csrf_token.group(1)
        print("PASS: Got CSRF token")
        
        # Now login as admin with CSRF token
        print("2. Testing login...")
        response = client.post('/login', data={
            'username': 'admin',
            'password': 'Admin@2024',
            'csrf_token': csrf_token
        }, follow_redirects=True)
        
        if response.status_code == 200:
            print("PASS: Login successful")
        else:
            print(f"FAIL: Login failed: {response.status_code}")
            return
        
        # Test GET /add-user (should show form)
        print("3. Testing GET /add-user...")
        response = client.get('/add-user')
        if response.status_code == 200 and b'Add New User' in response.data:
            print("PASS: Add user form displays correctly")
            # Extract CSRF token from add user page
            csrf_token_add = re.search(r'name="csrf_token" value="([^"]+)"', response.data.decode())
            if csrf_token_add:
                csrf_token_add = csrf_token_add.group(1)
        else:
            print(f"FAIL: Add user form failed: {response.status_code}")
        
        # Test POST /add-user (create new user)
        print("4. Testing POST /add-user with valid data...")
        response = client.post('/add-user', data={
            'username': 'testuser123',
            'email': 'testuser@example.com',
            'password': 'TestPass@123',
            'role': 'user',
            'csrf_token': csrf_token_add
        }, follow_redirects=True)
        
        if response.status_code == 200:
            print("PASS: User created successfully")
        else:
            print(f"FAIL: User creation failed: {response.status_code}")
        
        # Test GET /users (should list all users including new one)
        print("5. Testing GET /users...")
        response = client.get('/users')
        if response.status_code == 200 and b'Add User' in response.data:
            print("PASS: Manage users page displays with Add User button")
        else:
            print(f"FAIL: Manage users page failed: {response.status_code}")
        
        # Test GET /edit-user/<id> (should show edit form with password field)
        print("6. Testing GET /edit-user...")
        new_user = User.query.filter_by(username='testuser123').first()
        if new_user:
            response = client.get(f'/edit-user/{new_user.id}')
            if response.status_code == 200 and b'Reset Password' in response.data:
                print("PASS: Edit user form displays with password reset section")
                # Extract CSRF token from edit user page
                csrf_token_edit = re.search(r'name="csrf_token" value="([^"]+)"', response.data.decode())
                if csrf_token_edit:
                    csrf_token_edit = csrf_token_edit.group(1)
            else:
                print(f"FAIL: Edit user form failed: {response.status_code}")
        
        # Test POST /edit-user/<id> with password reset
        print("7. Testing POST /edit-user with password reset...")
        if new_user:
            response = client.post(f'/edit-user/{new_user.id}', data={
                'username': 'testuser123',
                'email': 'testuser@example.com',
                'password': 'NewPass@456',
                'role': 'user',
                'csrf_token': csrf_token_edit
            }, follow_redirects=True)
            
            if response.status_code == 200 and b'User updated successfully' in response.data:
                print("PASS: Password reset successful")
            else:
                print(f"FAIL: Password reset failed: {response.status_code}")
        
        # Test login with new password
        print("8. Testing login with new password...")
        client.get('/logout')  # Logout first
        response = client.get('/login')
        csrf_token_login = re.search(r'name="csrf_token" value="([^"]+)"', response.data.decode())
        if csrf_token_login:
            csrf_token_login = csrf_token_login.group(1)
            response = client.post('/login', data={
                'username': 'testuser123',
                'password': 'NewPass@456',
                'csrf_token': csrf_token_login
            }, follow_redirects=True)
            
            if response.status_code == 200 and b'Dashboard' in response.data:
                print("PASS: Login with new password successful")
            else:
                print(f"FAIL: Login with new password failed: {response.status_code}")
        
        print("\nAll tests completed!")

if __name__ == '__main__':
    test_user_management()
