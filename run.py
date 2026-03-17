"""
Cloud Clinic — Role-Based Healthcare Management System
=======================================================
Roles: Admin | Doctor | Patient
Features: Video Consultation, Emergency QR, Prescriptions, Billing

Team:
  Darshan Ingalagi  — U15BM23S0064
  Anushree Ganiger  — U15BM23S0048

Department of BCA, People Tree Education Society
Affiliated to Rani Channamma University | 2025-26

Run:  python run.py
Open: http://127.0.0.1:5000
"""

from app import create_app

app = create_app()

if __name__ == '__main__':
    print("\n" + "="*60)
    print("  ☁  CLOUD CLINIC — Role-Based Healthcare System")
    print("  People Tree Education Society | BCA 2025-26")
    print("  Rani Channamma University")
    print("="*60)
    print("  ➜  http://127.0.0.1:5000")
    print()
    print("  ADMIN   → admin@cloudclinic.com     / admin123")
    print("  DOCTOR  → drrajesh@cloudclinic.com  / doctor123")
    print("  PATIENT → john@example.com           / patient123")
    print("="*60 + "\n")
    app.run(debug=True, host='127.0.0.1', port=5000)
