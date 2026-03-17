from app import db, login_manager
from flask_login import UserMixin
from datetime import datetime

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------
class Role(db.Model):
    __tablename__ = 'roles'
    id   = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    users = db.relationship('User', backref='role', lazy=True)

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    id        = db.Column(db.Integer, primary_key=True)
    username  = db.Column(db.String(80), unique=True, nullable=False)
    full_name = db.Column(db.String(120))
    email     = db.Column(db.String(120), unique=True, nullable=False)
    password  = db.Column(db.String(200), nullable=False)
    role_id   = db.Column(db.Integer, db.ForeignKey('roles.id'), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at= db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def role_name(self):
        return self.role.name if self.role else ''

    def is_admin(self):   return self.role_name == 'admin'
    def is_doctor(self):  return self.role_name == 'doctor'
    def is_patient(self): return self.role_name == 'patient'

# ---------------------------------------------------------------------------
# Doctor
# ---------------------------------------------------------------------------
class Doctor(db.Model):
    __tablename__ = 'doctors'
    id               = db.Column(db.Integer, primary_key=True)
    user_id          = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name             = db.Column(db.String(100), nullable=False)
    specialization   = db.Column(db.String(100))
    department       = db.Column(db.String(100))
    phone            = db.Column(db.String(15))
    email            = db.Column(db.String(120))
    bio              = db.Column(db.Text)
    available_online = db.Column(db.Boolean, default=False)
    consultation_fee = db.Column(db.Float, default=0)
    is_active        = db.Column(db.Boolean, default=True)
    created_at       = db.Column(db.DateTime, default=datetime.utcnow)

    schedules     = db.relationship('DoctorSchedule', backref='doctor', lazy=True,
                                    cascade='all, delete-orphan')
    appointments  = db.relationship('Appointment', backref='doctor', lazy=True,
                                    foreign_keys='Appointment.doctor_id')
    doctor_visits = db.relationship('Visit', backref='doctor', lazy=True,
                                    foreign_keys='Visit.doctor_id')
    prescriptions = db.relationship('Prescription', backref='doctor', lazy=True,
                                    foreign_keys='Prescription.doctor_id')

class DoctorSchedule(db.Model):
    __tablename__ = 'doctor_schedules'
    id         = db.Column(db.Integer, primary_key=True)
    doctor_id  = db.Column(db.Integer, db.ForeignKey('doctors.id'), nullable=False)
    day        = db.Column(db.String(20), nullable=False)  # Monday … Sunday
    start_time = db.Column(db.String(5))   # HH:MM
    end_time   = db.Column(db.String(5))
    available  = db.Column(db.Boolean, default=True)

# ---------------------------------------------------------------------------
# Patient
# ---------------------------------------------------------------------------
class Patient(db.Model):
    __tablename__ = 'patients'
    id          = db.Column(db.Integer, primary_key=True)
    user_id     = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name        = db.Column(db.String(100), nullable=False)
    dob         = db.Column(db.Date)
    gender      = db.Column(db.String(10))
    blood_group = db.Column(db.String(5))
    phone       = db.Column(db.String(15))
    address     = db.Column(db.Text)
    allergy_info= db.Column(db.Text)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    appointments      = db.relationship('Appointment', backref='patient', lazy=True,
                                        foreign_keys='Appointment.patient_id')
    visits            = db.relationship('Visit', backref='patient', lazy=True,
                                        foreign_keys='Visit.patient_id')
    bills             = db.relationship('Bill', backref='patient', lazy=True,
                                        foreign_keys='Bill.patient_id')
    emergency_contacts= db.relationship('EmergencyContact', backref='patient', lazy=True)
    qr_codes          = db.relationship('QRCode', backref='patient', lazy=True)

# ---------------------------------------------------------------------------
# Appointment
# ---------------------------------------------------------------------------
class Appointment(db.Model):
    __tablename__ = 'appointments'
    id         = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    doctor_id  = db.Column(db.Integer, db.ForeignKey('doctors.id'), nullable=False)
    date_time  = db.Column(db.DateTime, nullable=False)
    type       = db.Column(db.String(20), default='in-person')   # in-person | video
    status     = db.Column(db.String(20), default='Scheduled')    # Scheduled|Completed|Cancelled
    notes      = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    visit      = db.relationship('Visit', backref='appointment', uselist=False)
    video_session = db.relationship('VideoSession', backref='appointment', uselist=False)

# ---------------------------------------------------------------------------
# Video Consultation
# ---------------------------------------------------------------------------
class VideoSession(db.Model):
    __tablename__ = 'video_sessions'
    id             = db.Column(db.Integer, primary_key=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointments.id'), nullable=False)
    room_code      = db.Column(db.String(50), unique=True, nullable=False)
    started_at     = db.Column(db.DateTime)
    ended_at       = db.Column(db.DateTime)
    status         = db.Column(db.String(20), default='waiting')  # waiting|active|ended
    notes          = db.Column(db.Text)

# ---------------------------------------------------------------------------
# Visit / Clinical
# ---------------------------------------------------------------------------
class Visit(db.Model):
    __tablename__ = 'visits'
    id             = db.Column(db.Integer, primary_key=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointments.id'), nullable=True)
    patient_id     = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    doctor_id      = db.Column(db.Integer, db.ForeignKey('doctors.id'), nullable=False)
    visit_date     = db.Column(db.DateTime, default=datetime.utcnow)
    diagnosis      = db.Column(db.Text)
    notes          = db.Column(db.Text)
    prescriptions  = db.relationship('Prescription', backref='visit', lazy=True)
    bills          = db.relationship('Bill', backref='visit', lazy=True,
                                     foreign_keys='Bill.visit_id')

class Prescription(db.Model):
    __tablename__ = 'prescriptions'
    id         = db.Column(db.Integer, primary_key=True)
    visit_id   = db.Column(db.Integer, db.ForeignKey('visits.id'), nullable=False)
    doctor_id  = db.Column(db.Integer, db.ForeignKey('doctors.id'), nullable=False)
    issue_date = db.Column(db.DateTime, default=datetime.utcnow)
    notes      = db.Column(db.Text)
    medicines  = db.relationship('Medicine', backref='prescription', lazy=True)

class Medicine(db.Model):
    __tablename__ = 'medicines'
    id              = db.Column(db.Integer, primary_key=True)
    prescription_id = db.Column(db.Integer, db.ForeignKey('prescriptions.id'), nullable=False)
    name            = db.Column(db.String(100), nullable=False)
    dosage          = db.Column(db.String(50))
    frequency       = db.Column(db.String(50))
    duration        = db.Column(db.String(50))

# ---------------------------------------------------------------------------
# Billing
# ---------------------------------------------------------------------------
class Bill(db.Model):
    __tablename__ = 'bills'
    id           = db.Column(db.Integer, primary_key=True)
    visit_id     = db.Column(db.Integer, db.ForeignKey('visits.id'), nullable=True)
    patient_id   = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    bill_date    = db.Column(db.DateTime, default=datetime.utcnow)
    status       = db.Column(db.String(20), default='Pending')
    description  = db.Column(db.Text)
    payments     = db.relationship('Payment', backref='bill', lazy=True)

class Payment(db.Model):
    __tablename__ = 'payments'
    id           = db.Column(db.Integer, primary_key=True)
    bill_id      = db.Column(db.Integer, db.ForeignKey('bills.id'), nullable=False)
    amount_paid  = db.Column(db.Float, nullable=False)
    payment_date = db.Column(db.DateTime, default=datetime.utcnow)
    method       = db.Column(db.String(30))
    status       = db.Column(db.String(20), default='Completed')

# ---------------------------------------------------------------------------
# Emergency / QR
# ---------------------------------------------------------------------------
class EmergencyContact(db.Model):
    __tablename__ = 'emergency_contacts'
    id         = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    name       = db.Column(db.String(100), nullable=False)
    relation   = db.Column(db.String(50))
    phone      = db.Column(db.String(15))

class QRCode(db.Model):
    __tablename__ = 'qr_codes'
    id           = db.Column(db.Integer, primary_key=True)
    patient_id   = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    qr_data      = db.Column(db.Text)
    generated_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active    = db.Column(db.Boolean, default=True)
