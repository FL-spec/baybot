#!/usr/bin/env python3
"""
Railway startup script that handles database initialization and starts the Flask app.
"""
import os
import sys
import time
from app import create_app

def wait_for_database(app, max_retries=30, delay=2):
    """Wait for database to be available."""
    from app import db
    
    for attempt in range(max_retries):
        try:
            with app.app_context():
                with db.engine.connect() as connection:
                    connection.execute(db.text('SELECT 1'))
                print("Database connection established!")
                return True
        except Exception as e:
            print(f"Database connection attempt {attempt + 1}/{max_retries} failed: {e}")
            if attempt < max_retries - 1:
                time.sleep(delay)
    
    print("Failed to connect to database after all retries")
    return False

def initialize_database(app):
    """Initialize database tables and default data."""
    with app.app_context():
        from app import db
        from app.models import Task, Room
        
        try:
            # Create all tables
            db.create_all()
            print("Database tables created successfully!")
            
            # Create default rooms if they don't exist
            if Room.query.count() == 0:
                print("Creating default rooms...")
                default_rooms = [
                    Room(number="101", status="Available"),
                    Room(number="102", status="Available"),
                    Room(number="201", status="Available"),
                    Room(number="202", status="Available"),
                    Room(number="301", status="Available"),
                    Room(number="302", status="Available"),
                ]
                
                for room in default_rooms:
                    db.session.add(room)
                
                db.session.commit()
                print(f"Created {len(default_rooms)} default rooms")
            else:
                print(f"Database already contains {Room.query.count()} rooms")
                
            return True
            
        except Exception as e:
            print(f"Database initialization failed: {e}")
            return False

def main():
    """Main startup function for Railway deployment."""
    print("Starting Railway deployment...")
    
    # Create Flask app with Railway configuration
    try:
        app = create_app('railway')
        print("Flask app created successfully")
        print(f"Database URL: {app.config.get('SQLALCHEMY_DATABASE_URI', 'Not configured')}")
    except Exception as e:
        print(f"Failed to create Flask app: {e}")
        sys.exit(1)
    
    # Wait for database to be available
    if not wait_for_database(app):
        print("Could not connect to database, exiting...")
        sys.exit(1)
    
    # Initialize database
    if not initialize_database(app):
        print("Database initialization failed, exiting...")
        sys.exit(1)
    
    print("Railway startup completed successfully!")
    return app

if __name__ == '__main__':
    app = main()
    
    # Get port from environment (Railway sets this)
    port = int(os.environ.get('PORT', 5000))
    
    # Start the Flask development server
    # Note: In production, you should use gunicorn instead
    print(f"Starting Flask app on port {port}...")
    app.run(host='0.0.0.0', port=port, debug=False)
