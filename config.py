import os

class Config:
    # Flask
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'sage-cafe-secret-key-dev-2024'
    
    # Google OAuth
    GOOGLE_CLIENT_ID = os.environ.get('GOOGLE_CLIENT_ID') or 'YOUR_GOOGLE_CLIENT_ID'
    GOOGLE_CLIENT_SECRET = os.environ.get('GOOGLE_CLIENT_SECRET') or 'YOUR_GOOGLE_CLIENT_SECRET'
    GOOGLE_DISCOVERY_URL = "https://accounts.google.com/.well-known/openid-configuration"
    
    # OTP Settings
    OTP_LENGTH = 6
    OTP_EXPIRY_MINUTES = 5
    
    # For production, set these environment variables:
    # export GOOGLE_CLIENT_ID='your-actual-client-id'
    # export GOOGLE_CLIENT_SECRET='your-actual-client-secret'
    # export SECRET_KEY='your-random-secret-key'
