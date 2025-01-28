from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required
from models import db, User
from werkzeug.security import check_password_hash , generate_password_hash
import os


# Create a Blueprint for authentication routes
auth_bp = Blueprint('auth', __name__)

admin_username = os.getenv('ADMIN_USERNAME')
admin_password_hash = os.getenv('ADMIN_PASSWORD_HASH')

# Login Route
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        # Check admin login
        if username == admin_username and check_password_hash(admin_password_hash, password):
            # Simulate an admin User object (if needed for Flask-Login)
            admin_user = User(username=admin_username, full_name="Admin", is_admin=True)
            login_user(admin_user)
            flash("Admin login successful!", "success")
            return redirect(url_for('admin.dashboard'))
        
# Check user login
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            flash("Login successful!", "success")
            return redirect(url_for('user.dashboard'))

        flash("Invalid credentials. Please try again.", "danger")
    return render_template('auth/login.html')

# Registration Route
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        full_name = request.form['full_name']
        qualification = request.form.get('qualification')
        dob = request.form['dob']

        # Check if the username already exists
        if User.query.filter_by(username=username).first():
            flash("Username already exists. Please choose another.", "danger")
            return redirect(url_for('auth.register'))

        # Create a new user
        hashed_password = generate_password_hash(password)
        new_user = User(username=username, password=hashed_password, full_name=full_name, qualification=qualification, dob=dob)

        db.session.add(new_user)
        db.session.commit()

        flash("Registration successful! Please log in.", "success")
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html')

# Logout Route
@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for('auth.login'))