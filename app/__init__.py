from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

db = SQLAlchemy()
migrate = Migrate()

def create_app(config_name=None):
    app = Flask(__name__, 
                static_folder='../static',
                template_folder='templates')
    
    # Determine configuration - all use Railway cloud database
    if config_name is None:
        if os.environ.get('RAILWAY_ENVIRONMENT_NAME'):
            config_name = 'railway'
        elif os.environ.get('FLASK_ENV') == 'production':
            config_name = 'production'
        else:
            config_name = 'development'
    
    print(f"Using configuration: {config_name}")
    
    # Verify DATABASE_URL is available
    database_url = os.environ.get('DATABASE_URL')
    if not database_url:
        raise ValueError("DATABASE_URL environment variable is required. All configurations use Railway cloud database.")
    
    # Load configuration
    from config import config
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)

    # Register blueprint
    from .routes import main
    app.register_blueprint(main)

    return app