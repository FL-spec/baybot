#!/usr/bin/env python3
"""
Local development script with Railway cloud database
"""
import os
from app import create_app, db
from dotenv import load_dotenv
import time
from sqlalchemy.exc import OperationalError

# Load environment variables
load_dotenv()

def initialize_database(app):
    """Initialize database tables if they don't exist."""
    with app.app_context():
        retries = 5
        delay = 2
        for i in range(retries):
            try:
                # Try to create all tables
                db.create_all()
                print("[OK] Database tables verified/created")
                
                # Check if we have any sample data
                from app.models import Room, Task
                room_count = Room.query.count()
                task_count = Task.query.count()
                
                print(f"Database status: {room_count} rooms, {task_count} tasks")
                
                # Create some sample rooms if none exist
                if room_count == 0:
                    print("Creating sample rooms...")
                    sample_rooms = [
                        Room(number="101", status="Available"),
                        Room(number="102", status="Available"),
                        Room(number="201", status="Available"),
                        Room(number="202", status="Occupied", occupied=True, occupied_by="John Doe"),
                        Room(number="301", status="Maintenance"),
                        Room(number="302", status="Cleaning"),
                    ]
                    
                    for room in sample_rooms:
                        db.session.add(room)
                    
                    db.session.commit()
                    print(f"[OK] Created {len(sample_rooms)} sample rooms")
                
                return # Exit the function on success
                   
            except OperationalError as e:
                if i < retries - 1:
                    print(f"[WARNING] Database connection failed. Retrying in {delay} seconds... ({i+1}/{retries})")
                    time.sleep(delay)
                else:
                    print(f"[WARNING] Database initialization error after {retries} retries: {e}")
            except Exception as e:
                print(f"[WARNING] An unexpected database initialization error occurred: {e}")
                import traceback
                traceback.print_exc()
                return # Exit on other errors

def main():
    print("Starting Flask app with Railway cloud database...")
    
    # Check if DATABASE_URL is available
    database_url = os.environ.get('DATABASE_URL')
    if not database_url:
        print("[ERROR] DATABASE_URL not found!")
        print("Please make sure your .env file contains:")
        print("DATABASE_URL=postgresql://your-railway-database-url")
        print("\nYou can find this URL in your Railway project dashboard.")
        return

    # Show database info (hide credentials)
    if '@' in database_url:
        db_info = database_url.split('@')[1] if '@' in database_url else 'unknown'
        print(f"[OK] Connected to Railway PostgreSQL: {db_info}")
    
    # Create app with development config (but using cloud database)
    app = create_app('development')
    
    # Initialize database
    initialize_database(app)
    
    # Run the app
    port = int(os.environ.get('PORT', 5000))
    host = os.environ.get('HOST', '127.0.0.1')

    print(f"\n[START] App running at http://{host}:{port}")
    print("[DASHBOARD] Dashboard: http://127.0.0.1:5000/")
    print("[ROOMS] Rooms: http://127.0.0.1:5000/rooms")
    print("[TASKS] Tasks: http://127.0.0.1:5000/tasks")
    print("\nUsing Railway cloud database for all operations.")
    
    app.run(host=host, port=port, debug=True)

if __name__ == '__main__':
    main()