from flask import Flask, render_template, request, redirect, url_for
from flask_login import LoginManager, current_user
from models import db, User
from dotenv import load_dotenv
import os
from routes.auth_routes import auth_bp
from routes.admin_routes import admin_bp  
from routes.user_routes import user_bp  
from werkzeug.security import generate_password_hash

# Load environment variables
load_dotenv()

app = Flask(__name__, template_folder='templates')


app.register_blueprint(auth_bp, url_prefix='/auth')  # Register auth routes
app.register_blueprint(admin_bp, url_prefix='/admin')  # URL prefix for admin dashboard
app.register_blueprint(user_bp, url_prefix='/user')  # URL prefix for user dashboard

# Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///quiz_master.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET_KEY')

# Initialize the database
db.init_app(app)

# Initialize Flask-Login
login_manager = LoginManager(app)
login_manager.login_view = 'auth.login'  # Updated to use Blueprint route

# Load user function for Flask-Login
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Ensure database tables are created
with app.app_context():
    db.create_all()
    print("✅ Database and tables created successfully.")
    
def create_admin_user():
    # Get the admin credentials from .env
    admin_username = os.getenv("ADMIN_USERNAME")
    admin_password = os.getenv("ADMIN_PASSWORD_HASH")
    
    # Check if the admin user already exists
    admin_exists = User.query.filter_by(username=admin_username).first()
    
    if not admin_exists:
        # If admin user does not exist, create a new one
        hashed_password = generate_password_hash(admin_password)
        admin_user = User(
            username='admin_username',
            password=hashed_password,
            full_name="Admin",
            qualification='Admin Qualified',
            dob=None,
            is_admin=True
        )
        
        # Add the admin user to the database
        db.session.add(admin_user)
        db.session.commit()

        print("Admin user added successfully!")
    else:
        print("Admin user already exists.")

with app.app_context():
 create_admin_user()

# Home Route
@app.route('/')
def home():
    return redirect(url_for('auth.login'))  # Redirect to login in auth_bp

# User Dashboard Route
@app.route('/user_dashboard')
def user_dashboard():
    return render_template('user_dashboard.html')

# Admin Dashboard Route
@app.route('/admin_dashboard')
def admin_dashboard():
    return render_template('admin_dashboard.html')

if __name__ == '__main__':
    app.run(debug=True)
