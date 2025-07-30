#!/usr/bin/env python3
"""
Local development script with cloud database
"""
import os
from app import create_app, db
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def initialize_database(app):
    """Initialize database tables if they don't exist."""
    with app.app_context():
        try:
            # Try to create all tables
            db.create_all()
            print("✓ Database tables verified/created")
            
            # Check if we have any sample data
            from app.models import Room, Task
            room_count = Room.query.count()
            task_count = Task.query.count()
            
            print(f"Database status: {room_count} rooms, {task_count} tasks")
            
            # Create some sample rooms if none exist
            if room_count == 0:
                sample_rooms = [
                    Room(number="101", status="Available"),
                    Room(number="102", status="Available"),
                    Room(number="201", status="Available"),
                    Room(number="202", status="Occupied", occupied=True, occupied_by="John Doe"),
                ]
                
                for room in sample_rooms:
                    db.session.add(room)
                
                db.session.commit()
                print(f"✓ Created {len(sample_rooms)} sample rooms")
                
        except Exception as e:
            print(f"⚠️  Database initialization error: {e}")
            print("This might be normal if tables already exist.")

def main():
    print("Starting Flask app with cloud database...")
    
    # Create app with cloud database configuration
    app = create_app('cloud_db')
    
    # Check if database URL is available
    database_url = os.environ.get('DATABASE_URL')
    if database_url:
        print("✓ Using cloud PostgreSQL database")
    else:
        print("⚠️  No DATABASE_URL found, using SQLite fallback")
    
    # Initialize database
    initialize_database(app)
    
    # Run the app
    port = int(os.environ.get('PORT', 5000))
    host = os.environ.get('HOST', '127.0.0.1')
    
    print(f"App running at http://{host}:{port}")
    app.run(host=host, port=port, debug=True)

if __name__ == '__main__':
    main()