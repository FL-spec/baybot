import os
import sys
from app import create_app
from flask_migrate import upgrade

def init_database():
    """Initialize database for Railway deployment."""
    try:
        app = create_app('railway')
        print(f"Created app with config: railway")
        print(f"Database URL: {app.config.get('SQLALCHEMY_DATABASE_URI', 'Not set')}")
    except Exception as e:
        print(f"Failed to create app: {e}")
        return False
    
    with app.app_context():
        from app import db
        from app.models import Task, Room
        
        try:
            print("Starting database initialization...")
            
            # Test database connection with SQLAlchemy 3.x syntax
            try:
                with db.engine.connect() as connection:
                    connection.execute(db.text('SELECT 1'))
                print("Database connection successful!")
            except Exception as conn_error:
                print(f"Database connection failed: {conn_error}")
                return False
            
            # Check if migrations directory exists and has version files
            migrations_exist = (os.path.exists('migrations') and 
                              os.path.exists('migrations/versions') and 
                              len(os.listdir('migrations/versions')) > 0)
            
            if not migrations_exist:
                print("No migrations found. Creating tables directly...")
                db.create_all()
                print("Database tables created successfully!")
            else:
                print("Running database migrations...")
                upgrade()
                print("Database migration completed successfully!")
            
            # Create default rooms if needed
            room_count = Room.query.count()
            print(f"Current room count: {room_count}")
            
            if room_count == 0:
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
                print("Default rooms created!")
            else:
                print(f"Found {room_count} existing rooms in database.")
                
            return True
                
        except Exception as e:
            print(f"Database initialization failed: {e}")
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