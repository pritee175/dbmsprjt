from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from functools import wraps
from db import get_connection, transaction
from decimal import Decimal, ROUND_HALF_UP

officer_bp = Blueprint('officer', __name__, template_folder='../../templates')


def officer_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if session.get('role_name') not in ('LOAN_OFFICER', 'ADMIN'):
            flash('Access denied', 'danger')
            return redirect(url_for('index'))
        return view(*args, **kwargs)
    return wrapper


@officer_bp.route('/pending')
@officer_required
def pending():
    with get_connection() as cnx:
        cur = cnx.cursor(dictionary=True)
        cur.execute("""
            SELECT l.loan_id, u.name, l.principal, l.term_months, l.interest_rate, l.loan_type, l.status 
            FROM loans l 
            JOIN borrowers b ON l.borrower_id = b.borrower_id 
            JOIN users u ON b.user_id = u.user_id 
            WHERE l.status='APPLIED' 
            ORDER BY l.created_at ASC
        """)
        loans = cur.fetchall()
        cur.close()
    return render_template('officer/pending_loans.html', loans=loans)


@officer_bp.route('/dashboard')
@officer_required
def dashboard():
    with get_connection() as cnx:
        cur = cnx.cursor(dictionary=True)
        # Pending applications
        cur.execute(
            """
            SELECT l.loan_id, u.name, l.principal, l.term_months, l.interest_rate, l.loan_type, l.status 
            FROM loans l 
            JOIN borrowers b ON l.borrower_id = b.borrower_id 
            JOIN users u ON b.user_id = u.user_id 
            WHERE l.status='APPLIED' 
            ORDER BY l.created_at ASC
            """
        )
        pending_loans = cur.fetchall()

        # Approved, awaiting disbursement
        cur.execute(
            """
            SELECT l.loan_id, u.name, l.principal, l.term_months, l.interest_rate, l.loan_type, l.status 
            FROM loans l 
            JOIN borrowers b ON l.borrower_id = b.borrower_id 
            JOIN users u ON b.user_id = u.user_id 
            WHERE l.status='APPROVED' 
            ORDER BY l.created_at ASC
            """
        )
        approved_loans = cur.fetchall()
        cur.close()
    return render_template('officer/dashboard.html', pending_loans=pending_loans, approved_loans=approved_loans)


@officer_bp.route('/approve/<int:loan_id>', methods=['POST'])
@officer_required
def approve(loan_id: int):
    with transaction() as cur:
        # Update loan status to APPROVED
        cur.execute("UPDATE loans SET status='APPROVED' WHERE loan_id=%s AND status='APPLIED'", (loan_id,))
        
        # Get loan details for schedule generation
        cur.execute("SELECT principal, term_months, interest_rate, loan_type FROM loans WHERE loan_id=%s", (loan_id,))
        loan = cur.fetchone()

        if loan:
            # Normalize types to Decimal/ints to avoid float math
            principal = Decimal(str(loan['principal']))
            term_months = int(loan['term_months'])
            interest_rate = Decimal(str(loan['interest_rate']))
            loan_type = loan['loan_type']

            # Simple EMI calculation (flat vs reducing)
            if loan_type == 'SIMPLE':
                total_amount = principal + (
                    principal * (interest_rate / Decimal('100')) * (Decimal(term_months) / Decimal('12'))
                )
                emi_amount = (total_amount / Decimal(term_months)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
            else:  # COMPOUND (reducing balance)
                monthly_rate = (interest_rate / Decimal('100')) / Decimal('12')
                if monthly_rate == 0:
                    emi_amount = (principal / Decimal(term_months)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
                else:
                    one_plus_r_pow_n = (Decimal('1') + monthly_rate) ** term_months
                    numerator = principal * monthly_rate * one_plus_r_pow_n
                    denominator = one_plus_r_pow_n - Decimal('1')
                    emi_amount = (numerator / denominator).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

            # Generate repayment schedule with monthly due dates
            for i in range(1, term_months + 1):
                # Use SQL DATE_ADD for accurate month increments
                cur.execute(
                    f"""
                    INSERT INTO repayment_schedule (loan_id, due_date, emi_amount, status)
                    VALUES (%s, DATE_ADD(CURRENT_DATE(), INTERVAL {i} MONTH), %s, 'PENDING')
                    """,
                    (loan_id, str(emi_amount))
                )
    
    flash('Loan approved and schedule generated', 'success')
    return redirect(url_for('officer.pending'))


@officer_bp.route('/reject/<int:loan_id>', methods=['POST'])
@officer_required
def reject(loan_id: int):
    with transaction() as cur:
        cur.execute("UPDATE loans SET status='REJECTED' WHERE loan_id=%s AND status='APPLIED'", (loan_id,))
    flash('Loan rejected', 'info')
    return redirect(url_for('officer.pending'))



