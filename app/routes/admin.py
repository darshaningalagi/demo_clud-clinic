from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required
from app import db, bcrypt
from app.models import User, Role, Doctor, Patient, Appointment, Bill, DoctorSchedule, Visit
from app.decorators import admin_required
from datetime import datetime

admin = Blueprint('admin', __name__, url_prefix='/admin')

@admin.route('/dashboard')
@login_required
@admin_required
def dashboard():
    stats = {
        'patients':  Patient.query.count(),
        'doctors':   Doctor.query.filter_by(is_active=True).count(),
        'today_appts': Appointment.query.filter(
            Appointment.date_time >= datetime.now().replace(hour=0,minute=0,second=0),
            Appointment.date_time <= datetime.now().replace(hour=23,minute=59,second=59)
        ).count(),
        'pending_bills': Bill.query.filter_by(status='Pending').count(),
        'total_appts': Appointment.query.count(),
        'recent_appts': Appointment.query.order_by(Appointment.created_at.desc()).limit(8).all(),
        'all_doctors': Doctor.query.filter_by(is_active=True).all(),
    }
    return render_template('admin/dashboard.html', stats=stats)

# ---- Doctor Management ----
@admin.route('/doctors')
@login_required
@admin_required
def doctors():
    all_docs = Doctor.query.order_by(Doctor.created_at.desc()).all()
    return render_template('admin/doctors.html', doctors=all_docs)

@admin.route('/doctors/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_doctor():
    if request.method == 'POST':
        email    = request.form.get('email','').strip().lower()
        username = request.form.get('username','').strip()
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
            return redirect(url_for('admin.add_doctor'))
        doctor_role = Role.query.filter_by(name='doctor').first()
        user = User(
            full_name=request.form.get('name',''),
            email=email, username=username,
            password=bcrypt.generate_password_hash(request.form.get('password','doctor123')).decode(),
            role=doctor_role
        )
        db.session.add(user)
        db.session.flush()
        doc = Doctor(
            user_id=user.id,
            name=request.form.get('name',''),
            specialization=request.form.get('specialization',''),
            department=request.form.get('department',''),
            phone=request.form.get('phone',''),
            email=email,
            bio=request.form.get('bio',''),
            available_online='available_online' in request.form,
            consultation_fee=float(request.form.get('consultation_fee',0) or 0)
        )
        db.session.add(doc)
        db.session.commit()
        flash(f'Doctor {doc.name} added successfully!', 'success')
        return redirect(url_for('admin.doctors'))
    return render_template('admin/add_doctor.html')

@admin.route('/doctors/<int:id>/toggle', methods=['POST'])
@login_required
@admin_required
def toggle_doctor(id):
    doc = Doctor.query.get_or_404(id)
    doc.is_active = not doc.is_active
    db.session.commit()
    flash(f'Doctor {"activated" if doc.is_active else "deactivated"}.', 'info')
    return redirect(url_for('admin.doctors'))

@admin.route('/doctors/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_doctor(id):
    doc = Doctor.query.get_or_404(id)
    if request.method == 'POST':
        doc.name = request.form.get('name', doc.name)
        doc.specialization = request.form.get('specialization', doc.specialization)
        doc.department = request.form.get('department', doc.department)
        doc.phone = request.form.get('phone', doc.phone)
        doc.bio = request.form.get('bio', doc.bio)
        doc.available_online = 'available_online' in request.form
        doc.consultation_fee = float(request.form.get('consultation_fee', 0) or 0)
        db.session.commit()
        flash('Doctor updated!', 'success')
        return redirect(url_for('admin.doctors'))
    return render_template('admin/edit_doctor.html', doctor=doc)

# ---- Patient Management ----
@admin.route('/patients')
@login_required
@admin_required
def patients():
    all_pats = Patient.query.order_by(Patient.created_at.desc()).all()
    return render_template('admin/patients.html', patients=all_pats)

# ---- Appointments ----
@admin.route('/appointments')
@login_required
@admin_required
def appointments():
    appts = Appointment.query.order_by(Appointment.date_time.desc()).all()
    return render_template('admin/appointments.html', appointments=appts)

# ---- Billing ----
@admin.route('/billing')
@login_required
@admin_required
def billing():
    bills = Bill.query.order_by(Bill.bill_date.desc()).all()
    return render_template('admin/billing.html', bills=bills)

@admin.route('/billing/<int:id>/pay', methods=['POST'])
@login_required
@admin_required
def mark_paid(id):
    from app.models import Payment
    b = Bill.query.get_or_404(id)
    p = Payment(bill_id=b.id,
                amount_paid=b.total_amount,
                method=request.form.get('method','Cash'))
    db.session.add(p)
    b.status = 'Paid'
    db.session.commit()
    flash('Payment recorded!', 'success')
    return redirect(url_for('admin.billing'))

# ---- Reports ----
@admin.route('/reports')
@login_required
@admin_required
def reports():
    from app.models import VideoSession
    stats = {
        'total_patients': Patient.query.count(),
        'total_doctors':  Doctor.query.count(),
        'total_appts':    Appointment.query.count(),
        'video_sessions': VideoSession.query.count(),
        'revenue': sum(b.total_amount for b in Bill.query.filter_by(status='Paid').all()),
        'by_type': {
            'in_person': Appointment.query.filter_by(type='in-person').count(),
            'video':     Appointment.query.filter_by(type='video').count(),
        }
    }
    return render_template('admin/reports.html', stats=stats)
