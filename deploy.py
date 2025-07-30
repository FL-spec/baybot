import os
import sys
from app import create_app
from flask_migrate import upgrade, migrate, init, stamp
from app.models import Task, Room

def deploy():
    """Run deployment tasks."""
    app = create_app('railway')
    
    with app.app_context():
        # Create database tables
        from app import db
        
        # Initialize migration repository if it doesn't exist
        try:
            upgrade()
        except Exception as e:
            print(f"Migration failed: {e}")
            print("Initializing migration repository...")
            init()
            stamp()
            migrate(message='Initial migration')
            upgrade()
        
        # Create some default data if needed
        if Room.query.count() == 0:
            default_rooms = [
                Room(number="101", status="Available"),
                Room(number="102", status="Available"),
                Room(number="201", status="Available"),
                Room(number="202", status="Available"),
            ]
            for room in default_rooms:
                db.session.add(room)
            db.session.commit()
            print("Default rooms created!")

if __name__ == '__main__':
    deploy()