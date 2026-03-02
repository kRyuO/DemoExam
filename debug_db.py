import os
from sqlalchemy import inspect, create_engine

db_files = []
for root, dirs, files in os.walk('.'):
    for file in files:
        if file.endswith('.db'):
            path = os.path.join(root, file)
            size = os.path.getsize(path)
            db_files.append((path, size))

print(f"Found {len(db_files)} database files:")
for path, size in db_files:
    print(f"  {path} ({size} bytes)")
    try:
        engine = create_engine(f'sqlite:///{path}')
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        print(f"    Tables: {tables}")
    except Exception as e:
        print(f"    Error: {e}")

try:
    from app import create_app, db

    app = create_app()
    with app.app_context():
        db_path = app.config['SQLALCHEMY_DATABASE_URI'].replace('sqlite:///', '')
        print(f"\nApp database: {os.path.abspath(db_path)}")

        if os.path.exists(db_path):
            print(f"  File exists, size: {os.path.getsize(db_path)} bytes")

        inspector = inspect(db.engine)
        tables = inspector.get_table_names()
        print(f"  Tables: {tables}")
except Exception as e:
    print(f"Error checking app: {e}")