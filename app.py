from flask import Flask, redirect, url_for
from flask_login import LoginManager
from models import db, User
from dotenv import load_dotenv
import os
from routes.auth_routes import auth_bp
from routes.admin_routes import admin_bp  
from routes.user_routes import user_bp  
from datetime import datetime
from flask_migrate import Migrate

# Load environment variables
load_dotenv()

app = Flask(__name__, template_folder='templates')


app.register_blueprint(auth_bp, url_prefix='/auth')  
app.register_blueprint(admin_bp, url_prefix='/admin') 
app.register_blueprint(user_bp, url_prefix='/user') 

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///quiz_master.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET_KEY')

db.init_app(app)
migrate = Migrate(app, db)

login_manager = LoginManager(app)
login_manager.login_view = 'auth.login'  

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

with app.app_context():
    db.create_all()
    print("✅ Database and tables created successfully.")

def create_admin_user():
    admin_username = os.getenv('ADMIN_USERNAME')
    admin_password_hash = os.getenv('ADMIN_PASSWORD_HASH')

    admin_user = User.query.filter_by(username=admin_username).first()

    if not admin_user:
        admin_user = User(
            username=admin_username,
            password=admin_password_hash,
            full_name="Admin",
            qualification="Admin Qualified",
            dob=datetime.strptime('1990-01-01', '%Y-%m-%d'),  
            is_admin=True  
        )
        db.session.add(admin_user)
        db.session.commit()
        print("Admin user created successfully.")
    else:
        print("Admin user already exists.")

# Call the function to ensure admin user is created on startup
@app.before_request
def create_admin():
    create_admin_user()
# Home Route
@app.route('/')
def home():
    return redirect(url_for('auth.login'))  # Redirect to login in auth_bp

if __name__ == '__main__':
    app.run(debug=True)
