# User Management - Step by Step Walkthrough

## Getting Started

### 1. Start the Application
Open PowerShell or Command Prompt in your workspace folder and run:
```
.\.venv\Scripts\python.exe main.py
```

You should see:
```
 * Serving Flask app 'main'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
```

### 2. Open in Browser
Go to: `http://localhost:5000`

You'll see the login page.

---

## Login

### Step 1: Login as Admin
1. **Username field:** Type `admin`
2. **Password field:** Type `Admin@2024`
3. Click **Login button**

You'll see: Dashboard with various account management options.

---

## Manage Users Page

### Step 2: Navigate to Manage Users
From the Dashboard:
1. Look at the **left sidebar**
2. Find and click **"Manage Users"** link

You'll see a page titled "Manage Users" with:
- A table showing all users
- An "Add User" button in the top right

---

## Adding a New User

### Step 3: Click "Add User" Button
On the Manage Users page:
1. Click the **green "Add User"** button (top right)

You'll see the "Add New User" form with fields:
- Username (3-80 chars)
- Email address
- Password
- Role dropdown
- Password requirements list

### Step 4: Fill in User Details
Example - Adding user "john_doe":
1. **Username:** Type `john_doe`
2. **Email:** Type `john@example.com`
3. **Password:** Type `SecurePass@456` (must meet requirements shown)
4. **Role:** Select "User" (default) or "Admin"
5. Click **"Create User"** button

You'll see: Success message "User 'john_doe' created successfully!"
The page redirects to Manage Users and shows the new user in the list.

### Step 5: Verify User Created
Back on the Manage Users page:
- Find `john_doe` in the user table
- Verify Email: `john@example.com`
- Verify Role: `USER` or `ADMIN` (depending on what you selected)
- Verify Created At: Today's date/time

---

## Resetting a User Password

### Step 6: Click Edit Button
On the Manage Users page:
1. Find the user whose password you want to reset
2. Click the **yellow "Edit"** button on that row

You'll see the Edit User form with:
- Username (current value)
- Email (current value)
- Role dropdown (current selection)
- Password field (blank - labeled "Reset Password")

### Step 7: Enter New Password
1. In the **"New Password"** field, enter a secure password
   - Example: `NewPass@789`
   - Must meet the requirements shown on the form
2. You can also update username, email, or role if needed
3. Click **"Update User"** button

You'll see: Success message "User updated successfully!"

### Step 8: Verify User Can Login with New Password
1. Click **"Logout"** in the sidebar
2. You'll see the login page
3. Try logging in with:
   - **Username:** The user's username (e.g., `john_doe`)
   - **Password:** The new password you just set (e.g., `NewPass@789`)

If successful, you'll see the Dashboard.

---

## Changing a User's Role

### Step 9: Edit User Role
1. Go to **Manage Users**
2. Find the user and click **"Edit"**
3. In the **"Role"** dropdown:
   - Current role is highlighted
   - Change it to the other option (User → Admin or Admin → User)
4. Click **"Update User"**

You'll see: Role badge on the user's row changes to reflect new role.

---

## Deleting a User

### Step 10: Delete a User
1. Go to **Manage Users**
2. Find the user you want to delete
3. Click the **red "Delete"** button on that row
4. Click **OK** to confirm deletion

You'll see: User disappears from the list.

**Note:** You cannot delete your own account. Only other admins can delete your account.

---

## Managing Multiple Users

### Step 11: Add Another User (Example)
Repeat the "Adding a New User" steps:
1. Click "Add User"
2. Add `alice` (Email: `alice@example.com`, Password: `Alice@789`, Role: User)
3. Click "Create User"

Now you have both:
- john_doe
- alice

Both appear in the Manage Users table.

### Step 12: Promote User to Admin
1. Find `alice` in the Manage Users table
2. Click "Edit"
3. Change Role from "User" to "Admin"
4. Click "Update User"
5. Alice's role badge now shows "ADMIN" instead of "USER"

### Step 13: Reset Alice's Password
1. Find `alice` in the Manage Users table
2. Click "Edit"
3. Leave the password field blank (her password stays the same)
   OR enter a new password like `AliceNewPass@999`
4. Click "Update User"

If you left it blank, Alice still logs in with old password.
If you entered new password, Alice uses that new one.

---

## User List View

### What You See in the Manage Users Table

| Column | What It Shows |
|--------|---------------|
| Username | User's login name |
| Email | User's email address |
| Role | USER (read-only) or ADMIN (full access) - shown as colored badges |
| Created At | When account was created (date and time) |
| Last Login | When user last logged in (or "Never" if never logged in) |
| Actions | Edit and Delete buttons |

---

## Common Error Messages

| Message | Cause | Solution |
|---------|-------|----------|
| Username already exists | User has that name | Choose different username |
| Email already exists | Email in use | Choose different email |
| Password does not meet requirements | Password too weak | Follow requirements: 8+ chars, uppercase, lowercase, number, special |
| You cannot delete your own account | Trying to delete yourself | Ask another admin to delete you |

---

## Security Reminders

✓ Only admins can access user management
✓ All passwords are hashed (admin cannot see them)
✓ Password resets require new password entry
✓ Audit logs track who created/modified/deleted users
✓ Sessions expire after 30 minutes
✓ Failed login attempts lock account for 15 minutes

---

## Quick Checklist

- [ ] Started Flask app
- [ ] Opened http://localhost:5000
- [ ] Logged in as admin
- [ ] Went to Manage Users
- [ ] Created new user
- [ ] Verified new user in list
- [ ] Reset a user's password
- [ ] Changed a user's role
- [ ] Deleted a test user (optional)

All set! You now have full user management capability.
