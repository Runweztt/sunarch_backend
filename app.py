"""
SunArch Group — Flask Backend
Handles contact form submissions and appointment booking.
Designed for deployment on Vercel.
"""

import os
from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv

from routes.contact import contact_bp
from routes.appointment import appointment_bp
from routes.health import health_bp
from routes.blog import blog_bp

# Load environment variables
load_dotenv()

def create_app():
    app = Flask(__name__)

    # ─── CORS ───────────────────────────────────────────────────────────────
    # Allow requests from the Hostinger-hosted frontend and local dev
    allowed_origins = os.getenv('ALLOWED_ORIGINS', 'http://localhost:5173').split(',')
    CORS(app, resources={r"/api/*": {"origins": [o.strip() for o in allowed_origins]}})

    # ─── Config ──────────────────────────────────────────────────────────────
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-change-in-production')
    app.config['ENV'] = os.getenv('FLASK_ENV', 'production')
    app.config['DEBUG'] = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'

    # ─── Register Blueprints ─────────────────────────────────────────────────
    app.register_blueprint(health_bp, url_prefix='/api')
    app.register_blueprint(contact_bp, url_prefix='/api')
    app.register_blueprint(appointment_bp, url_prefix='/api')
    app.register_blueprint(blog_bp, url_prefix='/api')

    return app


app = create_app()

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=app.config['DEBUG'])
