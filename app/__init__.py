from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
import os

db = SQLAlchemy()
migrate = Migrate()

def create_app(config_name=None):
    app = Flask(__name__, 
                static_folder='../static',
                template_folder='templates')
    
    # Determine configuration
    if config_name is None:
        if os.environ.get('RAILWAY_ENVIRONMENT_NAME'):
            config_name = 'railway'
        elif os.environ.get('FLASK_ENV') == 'production':
            config_name = 'production'
        else:
            config_name = 'development'
    
    # Load configuration
    from config import config
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)

    # Register blueprint
    from .routes import main
    app.register_blueprint(main)

    # Create tables only in development
    if config_name == 'development':
        with app.app_context():
            from .models import Task, Room
            try:
                # Don't create tables here if using migrations
                print("Development mode - using migrations for database setup")
            except Exception as e:
                print(f"Error in development setup: {e}")

    return app