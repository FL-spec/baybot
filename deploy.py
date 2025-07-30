import os
import sys
from app import create_app
from flask_migrate import upgrade, migrate, init, stamp

def deploy():
    """Run deployment tasks."""
    
    # Check if we're running on Railway
    if os.environ.get('RAILWAY_ENVIRONMENT_NAME'):
        app = create_app('railway')
        print("Deploying to Railway environment...")
    else:
        # For local testing, use development config with SQLite
        app = create_app('development')
        print("Deploying to development environment...")
    
    with app.app_context():
        # Create database tables
        from app import db
        from app.models import Task, Room
        
        try:
            print(f"Database URL: {app.config.get('SQLALCHEMY_DATABASE_URI')}")
            
            # Test database connection
            try:
                with db.engine.connect() as connection:
                    connection.execute(db.text('SELECT 1'))
                print("Database connection successful!")
            except Exception as conn_error:
                print(f"Database connection failed: {conn_error}")
                raise
            
            # Check if migrations directory exists
            if not os.path.exists('migrations'):
                print("Migrations directory not found. Initializing...")
                init()
                migrate(message='Initial migration')
                print("Initial migration created!")
            
            # Try to run upgrade
            try:
                upgrade()
                print("Database migration completed successfully!")
            except Exception as upgrade_error:
                print(f"Migration upgrade failed: {upgrade_error}")
                print("Creating tables directly...")
                db.create_all()
                print("Tables created directly!")
        
            # Create some default data if needed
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
                print("Default rooms created!")
            else:
                print(f"Found {Room.query.count()} existing rooms.")
                
            print("Deployment completed successfully!")
            
        except Exception as e:
            print(f"Deployment failed: {e}")
            sys.exit(1)

if __name__ == '__main__':
    deploy()