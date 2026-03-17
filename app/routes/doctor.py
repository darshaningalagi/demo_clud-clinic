from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import Doctor, Patient, Appointment, Visit, Prescription, Medicine, Bill
from app.decorators import doctor_required
from datetime import datetime

doctor = Blueprint('doctor', __name__, url_prefix='/doctor')

def _get_doctor():
    return Doctor.query.filter_by(user_id=current_user.id).first()

@doctor.route('/dashboard')
@login_required
@doctor_required
def dashboard():
    doc = _get_doctor()
    if not doc:
        flash('Doctor profile not found. Contact admin.', 'danger')
        return redirect(url_for('auth.logout'))
    now = datetime.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    today_end   = now.replace(hour=23, minute=59, second=59, microsecond=999999)
    stats = {
        'today_appts': Appointment.query.filter(
            Appointment.doctor_id == doc.id,
            Appointment.date_time >= today_start,
            Appointment.date_time <= today_end,
            Appointment.status == 'Scheduled'
        ).count(),
        'total_patients': db.session.query(Appointment.patient_id).filter_by(
            doctor_id=doc.id).distinct().count(),
        'pending_appts': Appointment.query.filter_by(
            doctor_id=doc.id, status='Scheduled').count(),
        'upcoming': Appointment.query.filter(
            Appointment.doctor_id == doc.id,
            Appointment.date_time >= now,
            Appointment.status == 'Scheduled'
        ).order_by(Appointment.date_time).limit(6).all(),
    }
    return render_template('doctor/dashboard.html', doctor=doc, stats=stats)

@doctor.route('/appointments')
@login_required
@doctor_required
def appointments():
    doc = _get_doctor()
    appts = Appointment.query.filter_by(doctor_id=doc.id)\
                .order_by(Appointment.date_time.desc()).all()
    return render_template('doctor/appointments.html', appointments=appts, doctor=doc)

@doctor.route('/appointments/<int:id>/complete', methods=['GET', 'POST'])
@login_required
@doctor_required
def complete_appointment(id):
    doc = _get_doctor()
    appt = Appointment.query.filter_by(id=id, doctor_id=doc.id).first_or_404()
    if request.method == 'POST':
        appt.status = 'Completed'
        visit = Visit(
            appointment_id=appt.id,
            patient_id=appt.patient_id,
            doctor_id=doc.id,
            diagnosis=request.form.get('diagnosis',''),
            notes=request.form.get('notes','')
        )
        db.session.add(visit)
        db.session.flush()
        # medicines
        names  = request.form.getlist('med_name')
        doses  = request.form.getlist('med_dosage')
        freqs  = request.form.getlist('med_frequency')
        durs   = request.form.getlist('med_duration')
        if any(n.strip() for n in names):
            rx = Prescription(visit_id=visit.id, doctor_id=doc.id,
                              notes=request.form.get('rx_notes',''))
            db.session.add(rx)
            db.session.flush()
            for i, n in enumerate(names):
                if n.strip():
                    db.session.add(Medicine(
                        prescription_id=rx.id, name=n,
                        dosage=doses[i] if i<len(doses) else '',
                        frequency=freqs[i] if i<len(freqs) else '',
                        duration=durs[i] if i<len(durs) else ''
                    ))
        # auto-generate bill
        fee = doc.consultation_fee or 0
        if fee > 0:
            db.session.add(Bill(
                patient_id=appt.patient_id, visit_id=visit.id,
                total_amount=fee,
                description=f'Consultation with {doc.name}',
                status='Pending'
            ))
        db.session.commit()
        flash('Appointment completed. Visit & prescription saved.', 'success')
        return redirect(url_for('doctor.appointments'))
    return render_template('doctor/complete_appointment.html', appointment=appt, doctor=doc)

@doctor.route('/patients')
@login_required
@doctor_required
def patients():
    doc = _get_doctor()
    patient_ids = db.session.query(Appointment.patient_id)\
                    .filter_by(doctor_id=doc.id).distinct().all()
    pid_list = [p[0] for p in patient_ids]
    pats = Patient.query.filter(Patient.id.in_(pid_list)).all()
    return render_template('doctor/patients.html', patients=pats, doctor=doc)

@doctor.route('/patients/<int:id>')
@login_required
@doctor_required
def patient_detail(id):
    doc = _get_doctor()
    pat = Patient.query.get_or_404(id)
    visits = Visit.query.filter_by(patient_id=id, doctor_id=doc.id)\
                  .order_by(Visit.visit_date.desc()).all()
    return render_template('doctor/patient_detail.html', patient=pat, visits=visits, doctor=doc)

@doctor.route('/prescriptions')
@login_required
@doctor_required
def prescriptions():
    doc = _get_doctor()
    rxs = Prescription.query.filter_by(doctor_id=doc.id)\
              .order_by(Prescription.issue_date.desc()).all()
    return render_template('doctor/prescriptions.html', prescriptions=rxs, doctor=doc)

@doctor.route('/prescriptions/<int:id>')
@login_required
@doctor_required
def prescription_detail(id):
    rx = Prescription.query.get_or_404(id)
    return render_template('doctor/prescription_detail.html', prescription=rx)

@doctor.route('/profile', methods=['GET', 'POST'])
@login_required
@doctor_required
def profile():
    doc = _get_doctor()
    if request.method == 'POST':
        doc.bio = request.form.get('bio', doc.bio)
        doc.phone = request.form.get('phone', doc.phone)
        doc.available_online = 'available_online' in request.form
        doc.consultation_fee = float(request.form.get('consultation_fee', 0) or 0)
        # Update schedules
        DoctorSchedule = __import__('app.models', fromlist=['DoctorSchedule']).DoctorSchedule
        for s in doc.schedules:
            s.available = f'avail_{s.day}' in request.form
            s.start_time = request.form.get(f'start_{s.day}', s.start_time)
            s.end_time = request.form.get(f'end_{s.day}', s.end_time)
        db.session.commit()
        flash('Profile updated!', 'success')
        return redirect(url_for('doctor.profile'))
    return render_template('doctor/profile.html', doctor=doc)
