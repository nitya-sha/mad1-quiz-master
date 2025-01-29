from flask import Flask, render_template, request, redirect, url_for
from flask_login import LoginManager, current_user
from models import db, User
from dotenv import load_dotenv
import os
from routes.auth_routes import auth_bp
from routes.admin_routes import admin_bp  
from routes.user_routes import user_bp  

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
