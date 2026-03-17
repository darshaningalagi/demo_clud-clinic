# ☁️ Cloud Clinic
### Role-Based Digital Healthcare Management System

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0+-000000?style=for-the-badge&logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white)

</div>

---

## 👥 Team

| Name | Roll Number | Role |
|------|-------------|------|
| **Darshan Ingalagi** | U15BM23S0064 | Developer |
| **Anushree Ganiger** | U15BM23S0048 | Developer |

> **Department:** Bachelor of Computer Applications (BCA)  
> **Institution:** People Tree Education Society  
> **University:** Rani Channamma University  
> **Academic Year:** 2025 – 2026

---

## 📌 About the Project

**Cloud Clinic** is a fully role-based, web-based healthcare management platform. Every user — whether Admin, Doctor, or Patient — sees a completely different, purpose-built interface tailored to their role. No role can access another role's pages.

The system includes digital medical records, appointment scheduling, digital prescriptions, billing, emergency QR code identification, and a **live video consultation module** with real camera/microphone support.

---

## 🎭 Role-Based System Overview

The system has **3 completely isolated portals**, each with its own:
- Unique sidebar color scheme and branding
- Dedicated navigation menu
- Role-specific pages (no shared pages between roles)
- URL prefix guard (`/admin/`, `/doctor/`, `/patient/`)
- Decorator-based access control (`@admin_required`, `@doctor_required`, `@patient_required`)

```
Login → Role Detection → Redirect to Role Portal
  admin   → /admin/dashboard   (Dark Navy + Blue theme)
  doctor  → /doctor/dashboard  (Dark Green + Teal theme)
  patient → /patient/dashboard (Deep Purple theme)
```

---

## 🛡️ Admin Portal (`/admin/`)

**Who:** Hospital administrators and system managers.

| Page | URL | Description |
|------|-----|-------------|
| Dashboard | `/admin/dashboard` | Live stats: patients, doctors, today's appointments, pending bills, recent appointments |
| Add Doctor | `/admin/doctors/add` | Register a new doctor with credentials and specialization |
| Manage Doctors | `/admin/doctors` | View, edit, activate/deactivate any doctor |
| Edit Doctor | `/admin/doctors/<id>/edit` | Update doctor profile and video availability |
| All Patients | `/admin/patients` | Read-only view of all registered patients |
| All Appointments | `/admin/appointments` | View every appointment across all doctors |
| Billing | `/admin/billing` | View all bills, record payments (Cash/UPI/Card/Insurance) |
| Reports | `/admin/reports` | Revenue, appointment type breakdown, system summary |

---

## 👨‍⚕️ Doctor Portal (`/doctor/`)

**Who:** Registered doctors added by the admin.

| Page | URL | Description |
|------|-----|-------------|
| Dashboard | `/doctor/dashboard` | Today's appointments, upcoming schedule, profile summary |
| Appointments | `/doctor/appointments` | Full appointment list with Complete and Join Video buttons |
| Complete Appointment | `/doctor/appointments/<id>/complete` | Enter diagnosis, notes, and prescribe medicines inline |
| My Patients | `/doctor/patients` | All patients who have booked with this doctor |
| Patient Detail | `/doctor/patients/<id>` | Full visit history and prescriptions for a specific patient |
| Prescriptions | `/doctor/prescriptions` | All issued prescriptions with printable detail view |
| My Profile | `/doctor/profile` | Edit bio, phone, consultation fee, weekly schedule, video availability |

---

## 🧑 Patient Portal (`/patient/`)

**Who:** Patients who self-register or are registered by admin.

| Page | URL | Description |
|------|-----|-------------|
| Dashboard | `/patient/dashboard` | Health summary, upcoming appointments, recent prescriptions, pending bills |
| Find Doctors | `/patient/doctors` | Browse all active doctors with availability and video status |
| Book Appointment | `/patient/book/<doctor_id>` | Book in-person or video consultation with a doctor |
| My Appointments | `/patient/appointments` | All appointments with Cancel and Join Video buttons |
| My Prescriptions | `/patient/prescriptions` | All prescriptions from completed visits |
| My Bills | `/patient/bills` | Billing history with pending and paid totals |
| Emergency Info | `/patient/emergency` | Blood group, allergies, QR code generation, emergency contacts |
| My Profile | `/patient/profile` | Update phone, address, allergy info |

---

## 📹 Video Consultation Module

The video consultation system allows patients to book and join real video calls with doctors directly from the browser.

### How It Works

1. Patient books an appointment and selects **"Video Consultation"** as the type
2. A unique **room code** is auto-generated and stored in the database
3. Both the doctor and patient see a **"Join"** button on their appointments page
4. Clicking Join opens `/video/room/<appointment_id>` — a full-screen video room
5. The room uses the **browser's WebRTC API** (`getUserMedia`) for live camera and microphone
6. Controls: **Mute/Unmute**, **Camera On/Off**, **End Call**, **Fullscreen**
7. A live timer runs in the browser tab title during the session
8. Clicking **End Call** marks the session as ended and redirects back to appointments

> **Note:** The room uses local camera preview. For a production deployment, integrate a WebRTC signalling server (Daily.co, Agora, Twilio, or a custom WebRTC peer connection) using the stored `room_code` as the channel identifier.

---

## 🚨 Emergency QR Code System

- Every patient gets a unique QR code on their Emergency Info page
- The QR encodes the URL `/emergency/access/<patient_id>`
- That URL is **public** — no login required
- Scanning shows: **Blood Group**, **Allergies**, **Emergency Contacts**, Date of Birth, Gender
- Designed for first responders — works on any smartphone camera
- Patients can add multiple emergency contacts directly from the page
- The page can be printed and kept as a wallet card

---

## 🏗️ Project Structure

```
cloudclinic/
├── run.py                          ← Start the app from here
├── requirements.txt                ← Python dependencies
├── .gitignore
│
├── app/
│   ├── __init__.py                 ← App factory, DB init, seed data
│   ├── models.py                   ← All 13 database models
│   ├── decorators.py               ← @admin_required, @doctor_required, @patient_required
│   └── routes/
│       ├── __init__.py
│       ├── auth.py                 ← Login, Register, Logout, role redirect
│       ├── admin.py                ← All admin routes (/admin/*)
│       ├── doctor.py               ← All doctor routes (/doctor/*)
│       ├── patient.py              ← All patient routes (/patient/*)
│       ├── video.py                ← Video room join/end (/video/*)
│       └── shared.py               ← Public routes (emergency access)
│
├── templates/
│   ├── auth/
│   │   ├── login.html              ← Split-screen login with demo credentials
│   │   ├── register.html           ← Patient self-registration form
│   │   └── 403.html                ← Access denied page
│   ├── admin/
│   │   ├── base.html               ← Admin layout (navy/blue theme)
│   │   ├── dashboard.html
│   │   ├── doctors.html
│   │   ├── add_doctor.html
│   │   ├── edit_doctor.html
│   │   ├── patients.html
│   │   ├── appointments.html
│   │   ├── billing.html
│   │   └── reports.html
│   ├── doctor/
│   │   ├── base.html               ← Doctor layout (green/teal theme)
│   │   ├── dashboard.html
│   │   ├── appointments.html
│   │   ├── complete_appointment.html
│   │   ├── patients.html
│   │   ├── patient_detail.html
│   │   ├── prescriptions.html
│   │   ├── prescription_detail.html
│   │   └── profile.html
│   ├── patient/
│   │   ├── base.html               ← Patient layout (purple theme)
│   │   ├── dashboard.html
│   │   ├── doctors.html
│   │   ├── book.html
│   │   ├── appointments.html
│   │   ├── prescriptions.html
│   │   ├── bills.html
│   │   ├── emergency.html
│   │   └── profile.html
│   ├── video/
│   │   └── room.html               ← Full-screen video call room
│   └── shared/
│       └── emergency_access.html   ← Public QR scan page (no login)
│
└── static/
    └── css/
        └── main.css                ← All shared styles + role color variables
```

---

## 🗄️ Database Models

| Model | Description |
|-------|-------------|
| `Role` | User roles: admin, doctor, patient |
| `User` | Login accounts with hashed passwords and role assignment |
| `Doctor` | Doctor profiles, specialization, fee, online availability |
| `DoctorSchedule` | Weekly availability per doctor (Mon–Sun, time slots) |
| `Patient` | Patient profiles, blood group, allergies |
| `Appointment` | Appointments with type (in-person/video) and status |
| `VideoSession` | Video room codes, start/end times, session status |
| `Visit` | Clinical visit records linked to appointments |
| `Prescription` | Doctor-issued prescriptions linked to visits |
| `Medicine` | Individual medicines per prescription |
| `Bill` | Patient bills linked to visits |
| `Payment` | Payment records per bill |
| `EmergencyContact` | Emergency contacts per patient |
| `QRCode` | QR code records per patient |

---

## 🔐 Access Control

```python
# decorators.py
@admin_required   # Only admin can access
@doctor_required  # Only doctor can access
@patient_required # Only patient can access
```

Attempting to access another role's page returns a **403 Forbidden** page. All sensitive routes are protected with both `@login_required` and the role decorator.

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10 or higher → [python.org](https://python.org)
- pip (included with Python)
- Any modern browser (Chrome, Firefox, Edge)

### Installation & Run

```bash
# 1. Extract the project folder
cd cloudclinic

# 2. (Recommended) Create virtual environment
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate   # Mac/Linux

# 3. Install dependencies
pip install flask flask-sqlalchemy flask-login flask-bcrypt qrcode Pillow

# 4. Run the application
python run.py

# 5. Open browser
# http://127.0.0.1:5000
```

The database (`instance/clinic.db`) is created automatically on first run. Sample data including 1 admin, 2 doctors, and 1 patient is seeded automatically.

---

## 🔑 Login Credentials

| Role | Email | Password | Portal |
|------|-------|----------|--------|
| **Admin** | `admin@cloudclinic.com` | `admin123` | `/admin/dashboard` |
| **Doctor 1** | `drrajesh@cloudclinic.com` | `doctor123` | `/doctor/dashboard` |
| **Doctor 2** | `drpriya@cloudclinic.com` | `doctor123` | `/doctor/dashboard` |
| **Patient** | `john@example.com` | `patient123` | `/patient/dashboard` |

> New patients can self-register at `/register`

---

## 🗺️ All URL Routes

### Auth (Public)
| Method | URL | Description |
|--------|-----|-------------|
| GET/POST | `/login` | Login page |
| GET/POST | `/register` | Patient registration |
| GET | `/logout` | Logout and redirect to login |
| GET | `/emergency/access/<id>` | Public emergency info (no login needed) |

### Admin Routes (`/admin/*`) — Admin only
| Method | URL | Description |
|--------|-----|-------------|
| GET | `/admin/dashboard` | Main admin dashboard |
| GET | `/admin/doctors` | List all doctors |
| GET/POST | `/admin/doctors/add` | Add new doctor |
| GET/POST | `/admin/doctors/<id>/edit` | Edit doctor |
| POST | `/admin/doctors/<id>/toggle` | Activate/deactivate doctor |
| GET | `/admin/patients` | View all patients |
| GET | `/admin/appointments` | View all appointments |
| GET | `/admin/billing` | View all bills |
| POST | `/admin/billing/<id>/pay` | Record payment |
| GET | `/admin/reports` | Analytics and reports |

### Doctor Routes (`/doctor/*`) — Doctor only
| Method | URL | Description |
|--------|-----|-------------|
| GET | `/doctor/dashboard` | Doctor dashboard |
| GET | `/doctor/appointments` | My appointments |
| GET/POST | `/doctor/appointments/<id>/complete` | Complete appointment + prescribe |
| GET | `/doctor/patients` | My patients |
| GET | `/doctor/patients/<id>` | Patient visit history |
| GET | `/doctor/prescriptions` | All prescriptions I issued |
| GET | `/doctor/prescriptions/<id>` | Prescription detail (printable) |
| GET/POST | `/doctor/profile` | Edit my profile and schedule |

### Patient Routes (`/patient/*`) — Patient only
| Method | URL | Description |
|--------|-----|-------------|
| GET | `/patient/dashboard` | Patient health dashboard |
| GET | `/patient/doctors` | Browse all available doctors |
| GET/POST | `/patient/book/<doctor_id>` | Book appointment (in-person or video) |
| GET | `/patient/appointments` | My appointments |
| POST | `/patient/appointments/<id>/cancel` | Cancel an appointment |
| GET | `/patient/prescriptions` | My prescriptions |
| GET | `/patient/bills` | My bills |
| GET | `/patient/emergency` | Emergency info + QR code |
| POST | `/patient/emergency/add-contact` | Add emergency contact |
| GET/POST | `/patient/profile` | Edit my profile |

### Video Routes (`/video/*`) — Doctor or Patient
| Method | URL | Description |
|--------|-----|-------------|
| GET | `/video/room/<appointment_id>` | Join video consultation room |
| POST | `/video/end/<appointment_id>` | End video session |

---

## 🔧 Troubleshooting

**`ModuleNotFoundError: No module named 'flask'`**
```bash
pip install flask flask-sqlalchemy flask-login flask-bcrypt qrcode Pillow
```

**`Address already in use` — port 5000 busy**
```bash
# Edit last line of run.py:
app.run(debug=True, host='127.0.0.1', port=5001)
# Then open: http://127.0.0.1:5001
```

**Camera not working in video room**
> The browser requires HTTPS for camera access on most browsers except `localhost`. Running on `127.0.0.1:5000` works without HTTPS.

**Want to reset all data**
```bash
# Delete the database file and restart
rm instance/clinic.db
python run.py
```

**`python` not recognized on Windows**
```bash
py run.py
# or
python3 run.py
```

---

## 🔮 Future Enhancements

- [ ] WebRTC peer-to-peer video via Daily.co or Agora API
- [ ] SMS/Email appointment reminders
- [ ] Mobile app (Android/iOS)
- [ ] Government health scheme integration (Ayushman Bharat)
- [ ] AI-based disease prediction from visit history
- [ ] Multi-hospital/multi-branch support
- [ ] Patient-side bill online payment (Razorpay / Stripe)
- [ ] HL7/FHIR compliance for health data interoperability
- [ ] Lab report upload and management
- [ ] Doctor rating and review system

---

## 📦 Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `flask` | ≥ 3.0.0 | Web framework |
| `flask-sqlalchemy` | ≥ 3.1.0 | ORM for database |
| `flask-login` | ≥ 0.6.3 | Session authentication |
| `flask-bcrypt` | ≥ 1.0.1 | Password hashing |
| `qrcode` | ≥ 7.4.0 | QR code image generation |
| `Pillow` | ≥ 10.0.0 | Image processing (for QR) |

---

## 📄 License

This project was developed as an academic submission for the Bachelor of Computer Applications (BCA) program.

**Institution:** People Tree Education Society  
**University:** Rani Channamma University  
**Academic Year:** 2025 – 2026

---

<div align="center">

**Cloud Clinic** — Built with ❤️ by  
**Darshan Ingalagi** (U15BM23S0064) & **Anushree Ganiger** (U15BM23S0048)  
BCA · People Tree Education Society · Rani Channamma University · 2025–26

</div>
