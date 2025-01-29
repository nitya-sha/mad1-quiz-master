from flask import Blueprint, render_template
from flask_login import login_required, current_user
from flask import flash, redirect, url_for

user_bp = Blueprint('user', __name__)

@user_bp.route('/user_dashboard')
@login_required
def user_dashboard():
    # Users should be logged in to access this page
    if current_user.is_admin:
        flash("Access denied. Users only.", "danger")
        return redirect(url_for('auth.login'))  # Redirect admins to login

    return render_template('user_dashboard.html')
