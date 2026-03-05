# Command Line User Management

Since the registration screen has been removed, users are managed via the command line.

## Available Commands

### 1. Initialize Database
```bash
python main.py init-db
```
Creates the database tables. Run this on first setup.

### 2. Add a New User
```bash
python main.py add-user
```
Interactive prompt to create a new user:
- Enter username
- Enter email
- Enter password
- Enter role (user/admin) - defaults to 'user'

**Example:**
```
$ python main.py add-user
Enter username: admin
Enter email: admin@example.com
Enter password: mypassword123
Enter role (user/admin) [default: user]: admin
✓ User 'admin' created successfully with role 'admin'!
```

### 3. List All Users
```bash
python main.py list-users
```
Displays all users in a formatted table with ID, username, email, and role.

**Example:**
```
$ python main.py list-users

======================================================================
ID    Username             Email                          Role
======================================================================
1     admin                admin@example.com              admin
2     john_doe             john@example.com               user
3     jane_smith           jane@example.com               user
======================================================================
```

### 4. Delete a User
```bash
python main.py delete-user
```
Interactive prompt to delete a user by username. Requires confirmation.

**Example:**
```
$ python main.py delete-user
Enter username to delete: john_doe
Are you sure you want to delete 'john_doe'? (yes/no): yes
✓ User 'john_doe' deleted successfully!
```

### 5. Change User Role
```bash
python main.py change-role
```
Change a user from 'user' to 'admin' or vice versa.

**Example:**
```
$ python main.py change-role
Enter username: jane_smith
Enter new role (user/admin): admin
✓ User 'jane_smith' role changed to 'admin'!
```

## Quick Start

1. **Initialize the database:**
   ```bash
   python main.py init-db
   ```

2. **Create an admin user:**
   ```bash
   python main.py add-user
   ```
   (Choose 'admin' role when prompted)

3. **Create additional users:**
   ```bash
   python main.py add-user
   ```
   (Choose 'user' role when prompted)

4. **View all users:**
   ```bash
   python main.py list-users
   ```

5. **Start the web app:**
   ```bash
   python main.py
   ```

6. **Login via the web interface** with the credentials you created
