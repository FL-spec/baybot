import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'a_default_secret_key'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///hotel_manager.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    DEBUG = True

class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
    DEBUG = False
    SECRET_KEY = os.environ.get('SECRET_KEY')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')

class RailwayConfig(ProductionConfig):
    # Railway-specific configuration
    DEBUG = False
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'railway-production-key'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')
    
    # Railway environment info
    RAILWAY_ENVIRONMENT = os.environ.get('RAILWAY_ENVIRONMENT_NAME', 'production')
    RAILWAY_PROJECT = os.environ.get('RAILWAY_PROJECT_NAME', 'hotel-manager')
    RAILWAY_SERVICE = os.environ.get('RAILWAY_SERVICE_NAME', 'backend')

# Configuration mapping
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'railway': RailwayConfig,
    'default': DevelopmentConfig
}