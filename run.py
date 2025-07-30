import os
from app import create_app

# Determine which config to use
if os.environ.get('RAILWAY_ENVIRONMENT_NAME'):
    app = create_app('railway')
elif os.environ.get('FLASK_ENV') == 'production':
    app = create_app('production')
else:
    app = create_app('development')

if __name__ == '__main__':
    # Railway provides PORT environment variable
    port = int(os.environ.get('PORT', 5000))
    
    # For Railway deployment
    if os.environ.get('RAILWAY_ENVIRONMENT_NAME'):
        app.run(host='0.0.0.0', port=port, debug=False)
    else:
        # Local development
        app.run(host='127.0.0.1', port=port, debug=True)