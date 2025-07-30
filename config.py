import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'a_default_secret_key'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    DEBUG = True

class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///hotel_manager.db'

class ProductionConfig(Config):
    DEBUG = False
    SECRET_KEY = os.environ.get('SECRET_KEY')
    SQLALCHEMY_DATABASE_URI = 'sqlite:///hotel_manager_prod.db'

class CloudDatabaseConfig(Config):
    """Configuration for local app with cloud database"""
    DEBUG = True  # Set to False for production
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-local-secret-key'
    
    # Railway PostgreSQL database connection
    database_url = os.environ.get('DATABASE_URL')
    if database_url:
        # Handle both postgres:// and postgresql:// schemes
        if database_url.startswith('postgres:'):
            database_url = database_url.replace('postgres:', 'postgresql:', 1)
        
        # Force psycopg3 driver by replacing postgresql:// with postgresql+psycopg://
        if database_url.startswith('postgresql:'):
            database_url = database_url.replace('postgresql:', 'postgresql+psycopg:', 1)
        
        SQLALCHEMY_DATABASE_URI = database_url
        
        # PostgreSQL connection pool settings
        SQLALCHEMY_ENGINE_OPTIONS = {
            'pool_size': 5,
            'pool_timeout': 20,
            'pool_recycle': 1800,
            'max_overflow': 10,
            'pool_pre_ping': True,  # Validates connections before use
            'connect_args': {
                'connect_timeout': 10,
                'application_name': 'hotel_manager_local'
            }
        }
    else:
        # Fallback to SQLite if no DATABASE_URL is provided
        SQLALCHEMY_DATABASE_URI = 'sqlite:///hotel_manager.db'
        SQLALCHEMY_ENGINE_OPTIONS = {}

class RailwayConfig(Config):
    DEBUG = False
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'railway-production-key'
    
    # Railway PostgreSQL database with SQLite fallback
    database_url = os.environ.get('DATABASE_URL')
    if database_url:
        # Handle both postgres:// and postgresql:// schemes
        if database_url.startswith('postgres:'):
            database_url = database_url.replace('postgres:', 'postgresql:', 1)
        
        # Force psycopg3 driver by replacing postgresql:// with postgresql+psycopg://
        if database_url.startswith('postgresql:'):
            database_url = database_url.replace('postgresql:', 'postgresql+psycopg:', 1)
        
        SQLALCHEMY_DATABASE_URI = database_url
        
        # PostgreSQL connection pool settings for Railway
        SQLALCHEMY_ENGINE_OPTIONS = {
            'pool_size': 3,
            'pool_timeout': 20,
            'pool_recycle': 1800,
            'max_overflow': 5,
            'pool_pre_ping': True,  # Validates connections before use
            'connect_args': {
                'connect_timeout': 10,
                'application_name': 'hotel_manager'
            }
        }
    else:
        # Fallback to SQLite if no DATABASE_URL is provided
        SQLALCHEMY_DATABASE_URI = 'sqlite:///railway_hotel_manager.db'
        SQLALCHEMY_ENGINE_OPTIONS = {}
    
    # Railway environment info
    RAILWAY_ENVIRONMENT = os.environ.get('RAILWAY_ENVIRONMENT_NAME', 'production')
    RAILWAY_PROJECT = os.environ.get('RAILWAY_PROJECT_NAME', 'hotel-manager')
    RAILWAY_SERVICE = os.environ.get('RAILWAY_SERVICE_NAME', 'backend')

# Configuration mapping
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'cloud_db': CloudDatabaseConfig,  # New configuration for cloud database
    'railway': RailwayConfig,
    'default': DevelopmentConfig
}