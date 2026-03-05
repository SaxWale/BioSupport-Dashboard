from main import app, db, User

DEFAULT_USER = 'admin'
DEFAULT_EMAIL = 'admin@example.com'
DEFAULT_PASS = 'Admin123!'

with app.app_context():
    db.create_all()
    existing = User.query.filter_by(username=DEFAULT_USER).first()
    if existing:
        print(f"Admin user '{DEFAULT_USER}' already exists (id={existing.id}).")
    else:
        user = User(username=DEFAULT_USER, email=DEFAULT_EMAIL, role='admin')
        user.set_password(DEFAULT_PASS)
        db.session.add(user)
        db.session.commit()
        print(f"Created admin user '{DEFAULT_USER}' with password '{DEFAULT_PASS}'.")
