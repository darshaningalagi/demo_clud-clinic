from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import Patient, Doctor, Appointment, Prescription, Bill, QRCode, EmergencyContact
from app.decorators import patient_required
from datetime import datetime
import qrcode, io, base64

patient = Blueprint('patient', __name__, url_prefix='/patient')

def _get_patient():
    return Patient.query.filter_by(user_id=current_user.id).first()

@patient.route('/dashboard')
@login_required
@patient_required
def dashboard():
    pat = _get_patient()
    if not pat:
        flash('Patient profile not found. Contact admin.', 'danger')
        return redirect(url_for('auth.logout'))
    now = datetime.now()
    upcoming = Appointment.query.filter(
        Appointment.patient_id == pat.id,
        Appointment.date_time >= now,
        Appointment.status == 'Scheduled'
    ).order_by(Appointment.date_time).limit(5).all()
    recent_rx = Prescription.query.join(Prescription.visit)\
        .filter_by(patient_id=pat.id)\
        .order_by(Prescription.issue_date.desc()).limit(3).all()
    pending_bills = Bill.query.filter_by(patient_id=pat.id, status='Pending').count()
    return render_template('patient/dashboard.html',
                           patient=pat, upcoming=upcoming,
                           recent_rx=recent_rx, pending_bills=pending_bills)

@patient.route('/profile', methods=['GET', 'POST'])
@login_required
@patient_required
def profile():
    pat = _get_patient()
    if request.method == 'POST':
        pat.phone   = request.form.get('phone', pat.phone)
        pat.address = request.form.get('address', pat.address)
        pat.allergy_info = request.form.get('allergy_info', pat.allergy_info)
        db.session.commit()
        flash('Profile updated!', 'success')
        return redirect(url_for('patient.profile'))
    return render_template('patient/profile.html', patient=pat)

@patient.route('/doctors')
@login_required
@patient_required
def doctors():
    all_docs = Doctor.query.filter_by(is_active=True).all()
    return render_template('patient/doctors.html', doctors=all_docs)

@patient.route('/book/<int:doctor_id>', methods=['GET', 'POST'])
@login_required
@patient_required
def book(doctor_id):
    pat = _get_patient()
    doc = Doctor.query.get_or_404(doctor_id)
    if request.method == 'POST':
        dt_str  = request.form.get('date_time','')
        appt_type = request.form.get('type','in-person')
        notes   = request.form.get('notes','')
        if not dt_str:
            flash('Please select a date and time.', 'danger')
            return redirect(url_for('patient.book', doctor_id=doctor_id))
        dt = datetime.strptime(dt_str, '%Y-%m-%dT%H:%M')
        appt = Appointment(
            patient_id=pat.id, doctor_id=doc.id,
            date_time=dt, type=appt_type, notes=notes, status='Scheduled'
        )
        db.session.add(appt)
        db.session.flush()
        if appt_type == 'video':
            from app.models import VideoSession
            import secrets
            room = secrets.token_urlsafe(8)
            vs = VideoSession(appointment_id=appt.id, room_code=room, status='waiting')
            db.session.add(vs)
        db.session.commit()
        flash(f'{"Video" if appt_type=="video" else "In-person"} appointment booked with {doc.name}!', 'success')
        return redirect(url_for('patient.appointments'))
    return render_template('patient/book.html', doctor=doc, patient=pat)

@patient.route('/appointments')
@login_required
@patient_required
def appointments():
    pat = _get_patient()
    appts = Appointment.query.filter_by(patient_id=pat.id)\
                .order_by(Appointment.date_time.desc()).all()
    return render_template('patient/appointments.html', appointments=appts, patient=pat)

@patient.route('/appointments/<int:id>/cancel', methods=['POST'])
@login_required
@patient_required
def cancel_appointment(id):
    pat = _get_patient()
    appt = Appointment.query.filter_by(id=id, patient_id=pat.id).first_or_404()
    if appt.status == 'Scheduled':
        appt.status = 'Cancelled'
        db.session.commit()
        flash('Appointment cancelled.', 'info')
    return redirect(url_for('patient.appointments'))

@patient.route('/prescriptions')
@login_required
@patient_required
def prescriptions():
    pat = _get_patient()
    rxs = Prescription.query.join(Prescription.visit)\
        .filter_by(patient_id=pat.id)\
        .order_by(Prescription.issue_date.desc()).all()
    return render_template('patient/prescriptions.html', prescriptions=rxs, patient=pat)

@patient.route('/bills')
@login_required
@patient_required
def bills():
    pat = _get_patient()
    all_bills = Bill.query.filter_by(patient_id=pat.id)\
                    .order_by(Bill.bill_date.desc()).all()
    return render_template('patient/bills.html', bills=all_bills, patient=pat)

@patient.route('/emergency')
@login_required
@patient_required
def emergency():
    pat = _get_patient()
    contacts = EmergencyContact.query.filter_by(patient_id=pat.id).all()
    # generate QR
    qr_url = f"/emergency/access/{pat.id}"
    qr_obj = qrcode.QRCode(version=1, box_size=8, border=4)
    qr_obj.add_data(qr_url)
    qr_obj.make(fit=True)
    img = qr_obj.make_image(fill_color=(26,58,92), back_color=(255,255,255))
    buf = io.BytesIO(); img.save(buf, format='PNG'); buf.seek(0)
    qr_img = base64.b64encode(buf.read()).decode()
    return render_template('patient/emergency.html', patient=pat,
                           contacts=contacts, qr_img=qr_img)

@patient.route('/emergency/add-contact', methods=['POST'])
@login_required
@patient_required
def add_contact():
    pat = _get_patient()
    ec = EmergencyContact(
        patient_id=pat.id,
        name=request.form.get('name',''),
        relation=request.form.get('relation',''),
        phone=request.form.get('phone','')
    )
    db.session.add(ec)
    db.session.commit()
    flash('Emergency contact added.', 'success')
    return redirect(url_for('patient.emergency'))
