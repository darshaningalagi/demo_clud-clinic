from functools import wraps
from flask import abort, flash, redirect, url_for
from flask_login import current_user

def role_required(*roles):
    """Decorator: allow only users whose role is in roles."""
    def decorator(f):
        @wraps(f)
        def wrapped(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Please log in first.', 'warning')
                return redirect(url_for('auth.login'))
            if current_user.role_name not in roles:
                abort(403)
            return f(*args, **kwargs)
        return wrapped
    return decorator

admin_required   = role_required('admin')
doctor_required  = role_required('doctor')
patient_required = role_required('patient')
