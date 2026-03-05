#!/usr/bin/env python
import os
import sys
import shutil

# Get the directory of this script
script_dir = os.path.dirname(os.path.abspath(__file__))
data_dir = os.path.join(script_dir, 'data')

# Remove the data directory entirely
if os.path.exists(data_dir):
    shutil.rmtree(data_dir)
    print(f"Removed {data_dir}")

# Recreate the data directory
os.makedirs(data_dir, exist_ok=True)
print(f"Created {data_dir}")

# Now import and create the database
from main import app, db

with app.app_context():
    db.create_all()
    print("Database created with all tables!")
    print("Tables:")
    inspector = db.inspect(db.engine)
    for table_name in inspector.get_table_names():
        print(f"  - {table_name}")
        columns = inspector.get_columns(table_name)
        for col in columns:
            print(f"      * {col['name']} ({col['type']})")
