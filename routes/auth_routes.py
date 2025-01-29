from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required
from models import db, User
from werkzeug.security import check_password_hash, generate_password_hash
import os
from datetime import datetime

# Create a Blueprint for authentication routes
auth_bp = Blueprint('auth', __name__)

admin_username = os.getenv('ADMIN_USERNAME')
admin_password_hash = os.getenv('ADMIN_PASSWORD_HASH')

# Ensure the admin user exists in the database
def ensure_admin():
    admin_user = User.query.filter_by(username=admin_username).first()
    if not admin_user:
        hashed_admin_password = admin_password_hash if admin_password_hash else generate_password_hash("admin123")
        new_admin = User(username=admin_username, password=hashed_admin_password, full_name="Admin", is_admin=True)
        db.session.add(new_admin)
        db.session.commit()

# Login Route
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        print("Form submitted")  # Debugging line
        username = request.form['username']
        password = request.form['password']

        # Check if the user exists in the database
        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):
            login_user(user)
            print(f"User: {user.username}, Admin: {user.is_admin}")

            if user.is_admin:
                flash("Admin login successful!", "success")
                return redirect(url_for('admin_dashboard'))  # Redirect to admin dashboard
            
            flash("Login successful!", "success")
            return redirect(url_for('user_dashboard'))  # Redirect to user dashboard

        flash("Invalid credentials. Please try again.", "danger")

    return render_template('login.html')

# Registration Route
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        print(request.form)  # Debugging line
        username = request.form.get('username')
        password = request.form.get('password')
        full_name = request.form.get('full_name')
        qualification = request.form.get('qualification')
        dob = request.form.get('dob')
        
        try:
            dob = datetime.strptime(dob, '%Y-%m-%d').date()
        except ValueError:
            flash("Invalid date format. Please use YYYY-MM-DD.", "danger")
            return redirect(url_for('auth.register'))

        # Check if the username already exists
        if User.query.filter_by(username=username).first():
            flash("Username already exists. Please choose another.", "danger")
            return redirect(url_for('auth.register'))

        # Hash the password before storing
        hashed_password = generate_password_hash(password, method="pbkdf2:sha256")
        new_user = User(username=username, password=hashed_password, full_name=full_name, qualification=qualification, dob=dob, is_admin=False)

        db.session.add(new_user)
        db.session.commit()

        flash("Registration successful! Please log in.", "success")
        return redirect(url_for('auth.login'))

    return render_template('register.html')

# Logout Route
@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for('auth.login'))
