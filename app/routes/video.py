from flask import Blueprint, render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from app import db
from app.models import Appointment, VideoSession, Patient, Doctor

video = Blueprint('video', __name__, url_prefix='/video')

def _can_access(appt):
    """Check if current user owns this video session."""
    if current_user.is_admin(): return True
    if current_user.is_doctor():
        doc = Doctor.query.filter_by(user_id=current_user.id).first()
        return doc and appt.doctor_id == doc.id
    if current_user.is_patient():
        pat = Patient.query.filter_by(user_id=current_user.id).first()
        return pat and appt.patient_id == pat.id
    return False

@video.route('/room/<int:appointment_id>')
@login_required
def room(appointment_id):
    appt = Appointment.query.get_or_404(appointment_id)
    if appt.type != 'video':
        flash('This is not a video appointment.', 'danger')
        return redirect(url_for('auth.index'))
    if not _can_access(appt):
        abort(403)
    vs = appt.video_session
    if not vs:
        flash('Video session not found.', 'danger')
        return redirect(url_for('auth.index'))
    if vs.status == 'waiting':
        from datetime import datetime
        vs.status = 'active'
        vs.started_at = datetime.utcnow()
        db.session.commit()
    return render_template('video/room.html', appointment=appt, session=vs)

@video.route('/end/<int:appointment_id>', methods=['POST'])
@login_required
def end_session(appointment_id):
    appt = Appointment.query.get_or_404(appointment_id)
    if not _can_access(appt):
        abort(403)
    vs = appt.video_session
    if vs:
        from datetime import datetime
        vs.status = 'ended'
        vs.ended_at = datetime.utcnow()
        db.session.commit()
    flash('Video consultation ended.', 'info')
    if current_user.is_doctor():
        return redirect(url_for('doctor.appointments'))
    return redirect(url_for('patient.appointments'))
