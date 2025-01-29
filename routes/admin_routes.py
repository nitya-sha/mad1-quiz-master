from flask import Blueprint, render_template, flash, redirect, url_for
from flask_login import login_required, current_user


admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/admin_dashboard')
@login_required
def admin_dashboard():
    # Only admin users should access this route
    if not current_user.is_admin:
        flash("Access denied. Admins only.", "danger")
        return redirect(url_for('auth.login'))  # Redirect non-admin users to login

    return render_template('admin_dashboard.html')
