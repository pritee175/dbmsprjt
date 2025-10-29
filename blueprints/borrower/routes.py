from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app
from functools import wraps
from db import get_connection, transaction
from werkzeug.utils import secure_filename
import os

borrower_bp = Blueprint('borrower', __name__, template_folder='../../templates')


def borrower_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if session.get('role_name') != 'BORROWER':
            flash('Access denied', 'danger')
            return redirect(url_for('index'))
        return view(*args, **kwargs)
    return wrapper


@borrower_bp.route('/dashboard')
@borrower_required
def dashboard():
    user_id = session['user_id']
    with get_connection() as cnx:
        cur = cnx.cursor(dictionary=True)
        cur.execute("""
            SELECT l.loan_id, l.status, l.principal, l.term_months, l.interest_rate 
            FROM loans l 
            JOIN borrowers b ON l.borrower_id = b.borrower_id 
            WHERE b.user_id = %s 
            ORDER BY l.created_at DESC
        """, (user_id,))
        loans = cur.fetchall()
        cur.close()
    return render_template('borrower/dashboard.html', loans=loans)


@borrower_bp.route('/apply', methods=['GET', 'POST'])
@borrower_required
def apply():
    if request.method == 'POST':
        principal = request.form.get('amount')
        term_months = request.form.get('term_months')
        interest_rate = request.form.get('interest_rate')
        interest_type_input = (request.form.get('interest_type') or '').upper()

        # Normalize interest type from UI to DB ENUM values
        if interest_type_input in ('SIMPLE', 'COMPOUND'):
            loan_type = interest_type_input
        elif interest_type_input == 'FLAT':
            loan_type = 'SIMPLE'
        elif interest_type_input == 'REDUCING':
            loan_type = 'COMPOUND'
        else:
            flash('Invalid interest type selected.', 'danger')
            return redirect(url_for('borrower.apply'))
        
        with transaction() as cur:
            # Get borrower_id for the user
            cur.execute("SELECT borrower_id FROM borrowers WHERE user_id = %s", (session['user_id'],))
            borrower_row = cur.fetchone()
            if not borrower_row:
                # Auto-create borrower profile for existing users without one
                # Ensure unique, non-null phone as per schema constraint
                default_phone = f"000000{session['user_id']}"
                cur.execute(
                    "INSERT INTO borrowers (user_id, phone) VALUES (%s, %s)",
                    (session['user_id'], default_phone[:15])
                )
                borrower_id = cur.lastrowid
            else:
                borrower_id = borrower_row['borrower_id']
            cur.execute(
                "INSERT INTO loans (borrower_id, principal, term_months, interest_rate, loan_type, status) VALUES (%s,%s,%s,%s,%s,'APPLIED')",
                (borrower_id, principal, term_months, interest_rate, loan_type)
            )
            loan_id = cur.lastrowid

            # Handle document uploads (optional)
            files = request.files.getlist('documents')
            allowed = current_app.config.get('ALLOWED_EXTENSIONS', set())
            upload_dir = current_app.config['UPLOAD_FOLDER']
            for f in files:
                if not f or f.filename == '':
                    continue
                filename = secure_filename(f.filename)
                ext = filename.rsplit('.', 1)[-1].lower() if '.' in filename else ''
                if allowed and ext not in allowed:
                    continue
                stored_name = f"loan_{loan_id}_" + filename
                save_path = os.path.join(upload_dir, stored_name)
                f.save(save_path)
                rel_path = os.path.join('static', 'uploads', stored_name)
                cur.execute(
                    "INSERT INTO loan_documents (loan_id, file_name, file_path, content_type) VALUES (%s,%s,%s,%s)",
                    (loan_id, filename, rel_path, f.mimetype)
                )
        flash('Loan application submitted', 'success')
        return redirect(url_for('borrower.dashboard'))
    return render_template('borrower/loan_apply.html')


@borrower_bp.route('/schedule/<int:loan_id>')
@borrower_required
def schedule(loan_id: int):
    with get_connection() as cnx:
        cur = cnx.cursor(dictionary=True)
        cur.execute("SELECT * FROM repayment_schedule WHERE loan_id=%s ORDER BY due_date", (loan_id,))
        schedule = cur.fetchall()
        cur.close()
    return render_template('borrower/repayment_schedule.html', schedule=schedule)


@borrower_bp.route('/repay/<int:loan_id>', methods=['GET', 'POST'])
@borrower_required
def repay(loan_id: int):
    if request.method == 'POST':
        amount_paid = request.form.get('amount')
        payment_mode = request.form.get('method')
        
        with transaction() as cur:
            # Get the next pending schedule
            cur.execute("""
                SELECT schedule_id FROM repayment_schedule 
                WHERE loan_id = %s AND status = 'PENDING' 
                ORDER BY due_date ASC LIMIT 1
            """, (loan_id,))
            schedule_row = cur.fetchone()
            
            if schedule_row:
                schedule_id = schedule_row['schedule_id']
                # Insert repayment
                cur.execute("""
                    INSERT INTO repayments (schedule_id, loan_id, amount_paid, payment_mode) 
                    VALUES (%s, %s, %s, %s)
                """, (schedule_id, loan_id, amount_paid, payment_mode))
                
                # Update schedule status
                cur.execute("""
                    UPDATE repayment_schedule 
                    SET status = 'PAID', paid_date = CURRENT_DATE() 
                    WHERE schedule_id = %s
                """, (schedule_id,))
                
                # Insert ledger entry
                cur.execute("""
                    INSERT INTO ledger (loan_id, borrower_id, entry_type, amount, remarks) 
                    SELECT %s, borrower_id, 'REPAYMENT', %s, 'Loan repayment'
                    FROM loans WHERE loan_id = %s
                """, (loan_id, amount_paid, loan_id))
                
        flash('Repayment recorded', 'success')
        return redirect(url_for('borrower.dashboard'))
    return render_template('borrower/repay.html', loan_id=loan_id)



