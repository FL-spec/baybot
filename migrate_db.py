#!/usr/bin/env python3
"""
Database migration script for cloud database
"""
import os
from app import create_app, db
from flask_migrate import upgrade
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def main():
    print("Running database migrations on cloud database...")
    
    # Create app with cloud database configuration
    app = create_app('cloud_db')
    
    # Check database URL
    database_url = os.environ.get('DATABASE_URL')
    if database_url:
        print("✓ Using cloud PostgreSQL database")
        print(f"Database: {database_url.split('@')[0].split('://')[0]}://[CREDENTIALS_HIDDEN]@[HOST]/[DB]")
    else:
        print("⚠️  No DATABASE_URL found")
        return
    
    # Run migrations
    with app.app_context():
        try:
            print("Running flask db upgrade...")
            upgrade()
            print("✓ Migrations completed successfully!")
            
            # Verify tables exist
            from app.models import Room, Task
            room_count = Room.query.count()
            task_count = Task.query.count()
            print(f"✓ Database verified: {room_count} rooms, {task_count} tasks")
            
        except Exception as e:
            print(f"✗ Migration failed: {e}")
            import traceback
            traceback.print_exc()

if __name__ == '__main__':
    main()