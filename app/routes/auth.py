from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app import db, bcrypt
from app.models import User, Role, Patient

auth = Blueprint('auth', __name__)

def _redirect_by_role():
    if current_user.is_admin():   return redirect(url_for('admin.dashboard'))
    if current_user.is_doctor():  return redirect(url_for('doctor.dashboard'))
    if current_user.is_patient(): return redirect(url_for('patient.dashboard'))
    return redirect(url_for('auth.login'))

@auth.route('/')
def index():
    if current_user.is_authenticated:
        return _redirect_by_role()
    return redirect(url_for('auth.login'))

@auth.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return _redirect_by_role()
    if request.method == 'POST':
        email    = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        user = User.query.filter_by(email=email).first()
        if user and user.is_active and bcrypt.check_password_hash(user.password, password):
            login_user(user, remember=True)
            flash(f'Welcome back, {user.full_name or user.username}!', 'success')
            return _redirect_by_role()
        flash('Invalid email or password. Please try again.', 'danger')
    return render_template('auth/login.html')

@auth.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return _redirect_by_role()
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        email     = request.form.get('email', '').strip().lower()
        username  = request.form.get('username', '').strip()
        password  = request.form.get('password', '')
        confirm   = request.form.get('confirm_password', '')

        if password != confirm:
            flash('Passwords do not match.', 'danger')
            return render_template('auth/register.html')
        if User.query.filter_by(email=email).first():
            flash('An account with this email already exists.', 'danger')
            return render_template('auth/register.html')
        if User.query.filter_by(username=username).first():
            flash('Username already taken.', 'danger')
            return render_template('auth/register.html')

        patient_role = Role.query.filter_by(name='patient').first()
        user = User(
            full_name=full_name, email=email, username=username,
            password=bcrypt.generate_password_hash(password).decode(),
            role=patient_role
        )
        db.session.add(user)
        db.session.flush()

        import datetime
        dob_str = request.form.get('dob', '')
        dob = datetime.datetime.strptime(dob_str, '%Y-%m-%d').date() if dob_str else None
        pat = Patient(
            user_id=user.id, name=full_name,
            dob=dob,
            gender=request.form.get('gender', ''),
            blood_group=request.form.get('blood_group', ''),
            phone=request.form.get('phone', ''),
            address=request.form.get('address', ''),
            allergy_info=request.form.get('allergy_info', '')
        )
        db.session.add(pat)
        db.session.commit()
        flash('Account created! Please log in.', 'success')
        return redirect(url_for('auth.login'))
    return render_template('auth/register.html')

@auth.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))

@auth.errorhandler(403)
def forbidden(e):
    return render_template('auth/403.html'), 403
