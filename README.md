Loan Management System (Flask + MySQL)

Overview
This is a professional web-based Loan Management System using Flask, MySQL, HTML, and CSS (Bootstrap for styling). It connects to an existing MySQL Workbench database named loan_management.

Features
- Authentication: Login, Register (Borrower), Logout with hashed passwords
- Role-based dashboards: Borrower, Loan Officer, Disbursement Officer, Accountant, Admin
- Borrower: Apply for loan, view applications, repayment schedule, make repayments
- Loan Officer: View pending, approve/reject (approval generates schedule)
- Disbursement Officer: Disburse loans and auto ledger entry
- Admin/Accountant: Reports (overdue, outstanding, penalties, closed)
- SQL automation: triggers and procedures for repayment handling, penalties, closing

Project Structure
- app.py: Flask app factory, blueprints registration
- config.py: MySQL config via env vars
- db.py: mysql.connector connection pooling and transaction helper
- blueprints/: modular routes (auth, borrower, officer, disbursement, admin)
- templates/: Jinja HTML templates
- static/css/style.css: styles (Bootstrap CDN included)
- sql/triggers_and_procedures.sql: triggers/procedures

Prerequisites
- Python 3.10+
- MySQL Server and Workbench
- Existing database loan_management with tables: roles, users, borrowers, loans, repayment_schedule, repayments, penalties, ledger

Setup
1) Create and activate venv
   python -m venv .venv
   .venv\\Scripts\\activate

2) Install dependencies
   pip install flask mysql-connector-python werkzeug

3) Configure DB credentials (Environment Variables)
   set DB_HOST=localhost
   set DB_USER=root
   set DB_PASSWORD=YOUR_PASSWORD
   set DB_NAME=loan_management

4) Seed roles (if not present)
   INSERT INTO roles(name) VALUES ('Borrower'),('Loan Officer'),('Disbursement Officer'),('Accountant'),('Admin');

5) Load SQL automation (optional if already present)
   Run the statements in sql/triggers_and_procedures.sql in Workbench.

Run
   python app.py
Open http://127.0.0.1:5000

Notes
- Procedures used: sp_approve_loan, sp_make_repayment
- Triggers handle schedule/ledger updates, penalties, and closing
- Adjust penalty logic and EMI formulas to match your policy
- Update SECRET_KEY in app.py for production






