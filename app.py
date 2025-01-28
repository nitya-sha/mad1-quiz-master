from flask import Flask, render_template, request, redirect, url_for
from models import db
import os

app = Flask(__name__, template_folder='templates')

os.makedirs(os.path.join(os.getcwd(), 'instance'), exist_ok=True)

# Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///quiz_master.db'  # SQLite database file
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize the database
db.init_app(app)

with app.app_context():
    db.create_all()
    print("✅ Database and tables created successfully.")

# Simple in-memory storage for demo purposes
users = []

@app.route('/')
def home():
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    print("Rendering login.html")
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        # Simple authentication logic
        for user in users:
            if user['email'] == email and user['password'] == password:
                return f"Welcome back, {user['full_name']}!"
        return "Invalid credentials. Please try again."
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    print("Rendering register.html")

    if request.method == 'POST':
        # Capture form data
        email = request.form['email']
        password = request.form['password']
        full_name = request.form['full_name']
        qualification = request.form['qualification']
        dob = request.form['dob']
        # Save the user to the list (can be replaced with DB later)
        users.append({
            'email': email,
            'password': password,
            'full_name': full_name,
            'qualification': qualification,
            'dob': dob
        })
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/userdashboard')
def user_dashboard():
    return render_template('userdashboard.html')

if __name__ == '__main__':
    app.run(debug=True)
