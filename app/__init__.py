import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt

db = SQLAlchemy()
login_manager = LoginManager()
bcrypt = Bcrypt()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def create_app():
    app = Flask(
        __name__,
        template_folder=os.path.join(BASE_DIR, 'templates'),
        static_folder=os.path.join(BASE_DIR, 'static')
    )
    app.config['SECRET_KEY'] = 'cloudclinic-rbac-2025'
    app.config['SQLALCHEMY_DATABASE_URI'] = (
        'sqlite:///' + os.path.join(BASE_DIR, 'instance', 'clinic.db')
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'warning'

    from app.routes.auth    import auth
    from app.routes.admin   import admin
    from app.routes.doctor  import doctor
    from app.routes.patient import patient
    from app.routes.video   import video
    from app.routes.shared  import shared

    for bp in [auth, admin, doctor, patient, video, shared]:
        app.register_blueprint(bp)

    os.makedirs(os.path.join(BASE_DIR, 'instance'), exist_ok=True)

    with app.app_context():
        db.create_all()
        _seed()

    return app


def _seed():
    from app.models import Role, User, Doctor, Patient, EmergencyContact, DoctorSchedule
    import datetime

    if Role.query.first():
        return

    for r in ['admin', 'doctor', 'patient']:
        db.session.add(Role(name=r))
    db.session.commit()

    admin_r   = Role.query.filter_by(name='admin').first()
    doctor_r  = Role.query.filter_by(name='doctor').first()
    patient_r = Role.query.filter_by(name='patient').first()

    # --- Admin ---
    admin_u = User(username='admin', email='admin@cloudclinic.com',
                   password=bcrypt.generate_password_hash('admin123').decode(),
                   role=admin_r, full_name='System Admin')
    db.session.add(admin_u)

    # --- Doctor ---
    doc_u = User(username='drrajesh', email='drrajesh@cloudclinic.com',
                 password=bcrypt.generate_password_hash('doctor123').decode(),
                 role=doctor_r, full_name='Dr. Rajesh Kumar')
    db.session.add(doc_u)

    doc_u2 = User(username='drpriya', email='drpriya@cloudclinic.com',
                  password=bcrypt.generate_password_hash('doctor123').decode(),
                  role=doctor_r, full_name='Dr. Priya Sharma')
    db.session.add(doc_u2)

    # --- Patient ---
    pat_u = User(username='john', email='john@example.com',
                 password=bcrypt.generate_password_hash('patient123').decode(),
                 role=patient_r, full_name='John Doe')
    db.session.add(pat_u)

    db.session.commit()

    doc1 = Doctor(user_id=doc_u.id, name='Dr. Rajesh Kumar',
                  specialization='General Medicine', department='OPD',
                  phone='9876543210', email='drrajesh@cloudclinic.com',
                  bio='15 years of experience in general medicine.',
                  available_online=True, consultation_fee=300)
    doc2 = Doctor(user_id=doc_u2.id, name='Dr. Priya Sharma',
                  specialization='Cardiology', department='Cardiology',
                  phone='9876543211', email='drpriya@cloudclinic.com',
                  bio='Expert cardiologist with 10 years experience.',
                  available_online=True, consultation_fee=500)
    db.session.add_all([doc1, doc2])
    db.session.commit()

    # Doctor schedules
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
    for day in days:
        db.session.add(DoctorSchedule(doctor_id=doc1.id, day=day,
                                      start_time='09:00', end_time='17:00', available=True))
        db.session.add(DoctorSchedule(doctor_id=doc2.id, day=day,
                                      start_time='10:00', end_time='18:00', available=True))
    db.session.commit()

    pat = Patient(user_id=pat_u.id, name='John Doe',
                  dob=datetime.date(1995, 6, 15), gender='Male',
                  blood_group='O+', phone='9123456780',
                  address='123 MG Road, Hubli', allergy_info='Penicillin')
    db.session.add(pat)
    db.session.commit()

    ec = EmergencyContact(patient_id=pat.id, name='Jane Doe',
                          relation='Spouse', phone='9123456781')
    db.session.add(ec)
    db.session.commit()
