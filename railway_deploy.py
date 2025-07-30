#!/usr/bin/env python3
"""
Optimized Railway deployment script for hotel manager dashboard.
This script handles database initialization and starts the Flask app using gunicorn.
"""
import os
import sys
import time
import subprocess
from app import create_app

def check_environment():
    """Check if all required environment variables are set."""
    print("Checking Railway environment...")
    
    required_vars = ['PORT']
    missing_vars = []
    
    for var in required_vars:
        if not os.environ.get(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"Warning: Missing environment variables: {missing_vars}")
    else:
        print("All required environment variables are set.")
    
    # Show database configuration
    database_url = os.environ.get('DATABASE_URL')
    if database_url:
        # Hide sensitive parts of the URL
        safe_url = database_url.split('@')[0].split('://')
        if len(safe_url) > 1:
            print(f"Database: {safe_url[0]}://[CREDENTIALS_HIDDEN]@[HOST]/[DB]")
        else:
            print("Database: URL format not recognized")
    else:
        print("Database: No DATABASE_URL found, using SQLite fallback")

def wait_for_database(app, max_retries=20, delay=3):
    """Wait for database to be available with shorter timeout for Railway health checks."""
    from app import db
    import psycopg2
    
    print("Testing database connectivity...")
    print("Note: PostgreSQL on Railway may take time to become available...")
    
    for attempt in range(max_retries):
        try:
            with app.app_context():
                # Use a more robust connection test
                with db.engine.connect() as connection:
                    result = connection.execute(db.text('SELECT 1'))
                    result.fetchone()  # Actually fetch the result
                print(f"✓ Database connection established (attempt {attempt + 1})")
                return True
        except (Exception, psycopg2.OperationalError) as e:
            error_msg = str(e)
            if "does not exist" in error_msg.lower():
                print(f"✗ Database does not exist yet (attempt {attempt + 1}/{max_retries})")
            elif "connection" in error_msg.lower():
                print(f"✗ Connection failed (attempt {attempt + 1}/{max_retries}): Database starting up...")
            else:
                print(f"✗ Connection attempt {attempt + 1}/{max_retries} failed: {error_msg[:100]}...")
            
            if attempt < max_retries - 1:
                print(f"Waiting {delay} seconds before retry...")
                time.sleep(delay)
    
    print("✗ Failed to connect to database, will start with SQLite fallback")
    return False

def initialize_database(app):
    """Initialize database with proper error handling."""
    with app.app_context():
        from app import db
        from app.models import Task, Room
        from flask_migrate import upgrade
        
        try:
            print("Initializing database...")
            
            # Check for migrations
            migrations_exist = (os.path.exists('migrations') and 
                              os.path.exists('migrations/versions') and 
                              len(os.listdir('migrations/versions')) > 0)
            
            if migrations_exist:
                print("Running database migrations...")
                try:
                    upgrade()
                    print("✓ Database migrations completed")
                except Exception as migrate_error:
                    print(f"Migration failed: {migrate_error}")
                    print("Attempting to create tables directly...")
                    db.create_all()
                    print("✓ Database tables created directly")
            else:
                print("No migrations found, creating tables directly...")
                db.create_all()
                print("✓ Database tables created")
            
            # Verify table creation with retry logic
            room_count = 0
            task_count = 0
            max_verify_attempts = 3
            for verify_attempt in range(max_verify_attempts):
                try:
                    room_count = Room.query.count()
                    task_count = Task.query.count()
                    print(f"✓ Database verified: {room_count} rooms, {task_count} tasks")
                    break
                except Exception as verify_error:
                    if verify_attempt < max_verify_attempts - 1:
                        print(f"Database verification attempt {verify_attempt + 1} failed, retrying...")
                        time.sleep(2)
                    else:
                        print(f"✗ Database verification failed after {max_verify_attempts} attempts: {verify_error}")
                        return False
            
            # Create default data if needed
            if room_count == 0:
                print("Creating default rooms...")
                room_numbers = ["101", "102", "201", "202", "301", "302"]
                
                for room_num in room_numbers:
                    room = Room(
                        number=room_num,
                        occupied=False,
                        occupied_by=None,
                        status="Available"
                    )
                    db.session.add(room)
                
                try:
                    db.session.commit()
                    print(f"✓ Created {len(room_numbers)} default rooms")
                except Exception as commit_error:
                    print(f"Failed to create default rooms: {commit_error}")
                    db.session.rollback()
            
            return True
            
        except Exception as e:
            print(f"✗ Database initialization failed: {e}")
            import traceback
            traceback.print_exc()
            return False

def start_gunicorn():
    """Start the application with gunicorn."""
    port = os.environ.get('PORT', '5000')
    
    # Gunicorn configuration
    cmd = [
        'gunicorn',
        'run:app',
        '--bind', f'0.0.0.0:{port}',
        '--workers', '1',
        '--timeout', '120',
        '--preload',
        '--access-logfile', '-',
        '--error-logfile', '-',
        '--log-level', 'info'
    ]
    
    print(f"Starting gunicorn on port {port}...")
    print(f"Command: {' '.join(cmd)}")
    
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        print(f"✗ Gunicorn failed to start: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n✓ Application stopped")

def main():
    """Main deployment function."""
    print("=" * 50)
    print("🚂 Railway Hotel Manager Deployment v2.0")
    print("=" * 50)
    
    # Check environment
    check_environment()
    
    # Create Flask app
    try:
        app = create_app('railway')
        print("✓ Flask app created successfully")
    except Exception as e:
        print(f"✗ Failed to create Flask app: {e}")
        sys.exit(1)
    
    # Test database connection
    db_connected = wait_for_database(app)
    if not db_connected:
        print("⚠️  Starting without PostgreSQL, using SQLite fallback")
    
    # Initialize database (works with both PostgreSQL and SQLite)
    if not initialize_database(app):
        print("✗ Database initialization failed, exiting...")
        sys.exit(1)
    
    print("✓ Railway deployment setup completed successfully!")
    print("Starting web server...")
    
    # Start the web server
    start_gunicorn()

if __name__ == '__main__':
    main()
