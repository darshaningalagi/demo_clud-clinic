from flask import Blueprint, render_template
from app.models import Patient, EmergencyContact

shared = Blueprint('shared', __name__)

@shared.route('/emergency/access/<int:patient_id>')
def emergency_access(patient_id):
    p = Patient.query.get_or_404(patient_id)
    contacts = EmergencyContact.query.filter_by(patient_id=patient_id).all()
    return render_template('shared/emergency_access.html', patient=p, contacts=contacts)
