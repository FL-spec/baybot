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
    
    # Determine configuration
    if config_name is None:
        if os.environ.get('RAILWAY_ENVIRONMENT_NAME'):
            config_name = 'railway'
        elif os.environ.get('DATABASE_URL') and os.environ.get('FLASK_ENV') != 'development':
            config_name = 'cloud_db'  # Use cloud database configuration
        elif os.environ.get('FLASK_ENV') == 'production':
            config_name = 'production'
        else:
            config_name = 'development'
    
    print(f"Using configuration: {config_name}")
    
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