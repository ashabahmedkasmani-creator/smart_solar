
import os
from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(BASE_DIR, '.env'))

# Instance folder: Vercel uses writable /tmp; local PC uses project folder
if os.getenv('VERCEL') == '1':
    INSTANCE_DIR = '/tmp/instance'
else:
    INSTANCE_DIR = os.path.join(BASE_DIR, 'instance')

os.makedirs(INSTANCE_DIR, exist_ok=True)

# SQLite database path
DB_PATH = os.path.join(INSTANCE_DIR, 'solarease.db').replace('\\', '/')

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY') or 'dev-fallback-key'

    APP_NAME = os.getenv('APP_NAME', 'Smart Solar')
    APP_TITLE = os.getenv('APP_TITLE', 'Smart Solar')
    APP_TAGLINE = os.getenv('APP_TAGLINE', 'Solar Solutions')
    COMPANY_EMAIL = os.getenv('COMPANY_EMAIL', 'info@smartsolar.pk')
    COMPANY_PHONE = os.getenv('COMPANY_PHONE', '')

    DATABASE_URL = os.getenv('DATABASE_URL')

    # Email configuration
    MAIL_SERVER = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT = int(os.getenv('MAIL_PORT', 587))
    MAIL_USE_TLS = os.getenv('MAIL_USE_TLS', 'True').lower() in ['true', 'on', '1']
    MAIL_USERNAME = os.getenv('MAIL_USERNAME')
    MAIL_PASSWORD = os.getenv('MAIL_PASSWORD')
    MAIL_DEFAULT_SENDER = os.getenv('MAIL_DEFAULT_SENDER')

    # Google Auth Keys
    GOOGLE_CLIENT_ID = os.getenv('GOOGLE_CLIENT_ID')
    GOOGLE_CLIENT_SECRET = os.getenv('GOOGLE_CLIENT_SECRET')

    if not SECRET_KEY:
        print("WARNING: SECRET_KEY is not configured!")

    # Supabase PostgreSQL, or local SQLite fallback
    SQLALCHEMY_DATABASE_URI = (
        DATABASE_URL.strip()
        if DATABASE_URL and DATABASE_URL.strip()
        else f"sqlite:///{DB_PATH}"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False
