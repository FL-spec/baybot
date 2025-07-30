import os
import sys
import time
from app import create_app
from flask_migrate import upgrade

def wait_for_database(app, max_retries=30, delay=2):
    """Wait for database to be available with retries."""
    from app import db
    
    for attempt in range(max_retries):
        try:
            with app.app_context():
                with db.engine.connect() as connection:
                    connection.execute(db.text('SELECT 1'))
                print(f"Database connection established on attempt {attempt + 1}!")
                return True
        except Exception as e:
            print(f"Database connection attempt {attempt + 1}/{max_retries} failed: {e}")
            if attempt < max_retries - 1:
                time.sleep(delay)
    
    print("Failed to connect to database after all retries")
    return False

def init_database():
    """Initialize database for Railway deployment."""
    try:
        app = create_app('railway')
        print(f"Created app with config: railway")
        print(f"Database URL: {app.config.get('SQLALCHEMY_DATABASE_URI', 'Not set')}")
        print(f"Secret Key: {'SET' if app.config.get('SECRET_KEY') else 'NOT SET'}")
    except Exception as e:
        print(f"Failed to create app: {e}")
        return False
    
    # Wait for database to be available
    if not wait_for_database(app):
        print("Could not connect to database, exiting...")
        return False
    
    with app.app_context():
        from app import db
        from app.models import Task, Room
        
        try:
            print("Starting database initialization...")
            
            # Check if migrations directory exists and has version files
            migrations_exist = (os.path.exists('migrations') and 
                              os.path.exists('migrations/versions') and 
                              len(os.listdir('migrations/versions')) > 0)
            
            if migrations_exist:
                print("Running database migrations...")
                try:
                    upgrade()
                    print("Database migration completed successfully!")
                except Exception as migrate_error:
                    print(f"Migration failed: {migrate_error}")
                    print("Falling back to direct table creation...")
                    db.create_all()
                    print("Fallback table creation successful!")
            else:
                print("No migrations found. Creating tables directly...")
                db.create_all()
                print("Database tables created successfully!")
            
            # Verify tables exist
            inspector = db.inspect(db.engine)
            tables = inspector.get_table_names()
            print(f"Available tables: {tables}")
            
            # Create default rooms if needed
            room_count = Room.query.count()
            print(f"Current room count: {room_count}")
            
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
                    
                db.session.commit()
                print(f"Created {len(room_numbers)} default rooms!")
            else:
                print(f"Found {room_count} existing rooms in database.")
                
            return True
                
        except Exception as e:
            print(f"Database initialization failed: {e}")
            import traceback
            traceback.print_exc()
            
            # Try creating tables directly as fallback
            try:
                print("Attempting direct table creation as fallback...")
                db.create_all()
                print("Fallback table creation successful!")
                return True
            except Exception as fallback_error:
                print(f"Fallback also failed: {fallback_error}")
                return False

if __name__ == '__main__':
    success = init_database()
    if not success:
        sys.exit(1)
    print("Database initialization completed successfully!")
