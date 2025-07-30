#!/usr/bin/env python3
"""
Simplified Railway deployment script with focus on reliability.
"""
import os
import sys
import time
import subprocess
from app import create_app

def simple_db_wait():
    """Simple database connectivity check."""
    print("Waiting for database to be ready...")
    app = create_app('railway')
    
    from app import db
    max_attempts = 30
    
    for attempt in range(max_attempts):
        try:
            with app.app_context():
                db.engine.execute('SELECT 1')
            print(f"Database ready after {attempt + 1} attempts")
            return True
        except Exception as e:
            print(f"Attempt {attempt + 1}: Database not ready ({str(e)[:50]}...)")
            time.sleep(10)  # Wait 10 seconds between attempts
    
    print("Database connection failed after all attempts")
    return False

def simple_db_init():
    """Simple database initialization."""
    app = create_app('railway')
    
    with app.app_context():
        from app import db
        from app.models import Room, Task
        
        try:
            # Create tables
            db.create_all()
            print("Database tables created")
            
            # Add default rooms if none exist
            if Room.query.count() == 0:
                for room_num in ["101", "102", "201", "202", "301", "302"]:
                    room = Room(number=room_num, occupied=False, status="Available")
                    db.session.add(room)
                db.session.commit()
                print("Default rooms created")
            
            return True
        except Exception as e:
            print(f"Database init failed: {e}")
            return False

def start_app():
    """Start the application with gunicorn."""
    port = os.environ.get('PORT', '5000')
    
    cmd = [
        'gunicorn',
        'run:app',
        '--bind', f'0.0.0.0:{port}',
        '--workers', '1',
        '--timeout', '300',  # Increased timeout
        '--keep-alive', '5',
        '--max-requests', '1000',
        '--preload',
        '--access-logfile', '-',
        '--error-logfile', '-'
    ]
    
    print(f"Starting server on port {port}")
    subprocess.run(cmd)

if __name__ == '__main__':
    print("Railway Simple Deployment")
    print("=" * 30)
    
    if not simple_db_wait():
        print("Exiting due to database connection failure")
        sys.exit(1)
    
    if not simple_db_init():
        print("Warning: Database initialization had issues, but continuing...")
    
    start_app()
