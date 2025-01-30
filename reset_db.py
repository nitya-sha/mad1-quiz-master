from app import app, db  # Import the app and the db instance
from models import *  # Import all models to ensure they are included in the schema

with app.app_context():  # Ensure you're within the app context
    print("Dropping all tables...")
    db.drop_all()  # Drop all tables
    print("Creating all tables...")
    db.create_all()  # Create all tables based on your models
    print("Database reset successful!")

