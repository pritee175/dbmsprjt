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


@officer_bp.route('/review/<int:loan_id>')
@officer_required
def review(loan_id: int):
    """Detailed loan review page with customer info and documents"""
    with get_connection() as cnx:
        cur = cnx.cursor(dictionary=True)
        
        # Get complete loan and customer details
        cur.execute("""
            SELECT 
                l.loan_id, l.principal, l.term_months, l.interest_rate, 
                l.loan_type, l.status, l.created_at,
                u.user_id, u.name, u.email, b.phone,
                b.borrower_id
            FROM loans l 
            JOIN borrowers b ON l.borrower_id = b.borrower_id 
            JOIN users u ON b.user_id = u.user_id 
            WHERE l.loan_id = %s
        """, (loan_id,))
        loan = cur.fetchone()
        
        if not loan:
            flash('Loan not found', 'danger')
            return redirect(url_for('officer.dashboard'))
        
        # Get uploaded documents
        cur.execute("""
            SELECT document_id, file_name, file_path, uploaded_at 
            FROM loan_documents 
            WHERE loan_id = %s
            ORDER BY uploaded_at DESC
        """, (loan_id,))
        documents = cur.fetchall()
        
        # Calculate EMI for display
        principal = Decimal(str(loan['principal']))
        term_months = int(loan['term_months'])
        interest_rate = Decimal(str(loan['interest_rate']))
        loan_type = loan['loan_type']
        
        if loan_type == 'SIMPLE':
            total_interest = principal * (interest_rate / Decimal('100')) * (Decimal(term_months) / Decimal('12'))
            total_amount = principal + total_interest
            emi_amount = (total_amount / Decimal(term_months)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        else:
            monthly_rate = (interest_rate / Decimal('100')) / Decimal('12')
            if monthly_rate == 0:
                emi_amount = (principal / Decimal(term_months)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
                total_interest = Decimal('0')
            else:
                one_plus_r_pow_n = (Decimal('1') + monthly_rate) ** term_months
                numerator = principal * monthly_rate * one_plus_r_pow_n
                denominator = one_plus_r_pow_n - Decimal('1')
                emi_amount = (numerator / denominator).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
                total_interest = (emi_amount * Decimal(term_months)) - principal
        
        total_amount = principal + total_interest
        
        loan['emi_amount'] = float(emi_amount)
        loan['total_interest'] = float(total_interest)
        loan['total_amount'] = float(total_amount)
        
        cur.close()
    
    return render_template('officer/review_loan.html', loan=loan, documents=documents)


@officer_bp.route('/approve/<int:loan_id>', methods=['POST'])
@officer_required
def approve(loan_id: int):
    officer_notes = request.form.get('officer_notes', '').strip()
    
    with transaction() as cur:
        # Update loan status to APPROVED with officer notes
        cur.execute("""
            UPDATE loans 
            SET status='APPROVED', 
                officer_notes=%s,
                reviewed_at=NOW(),
                reviewed_by=%s
            WHERE loan_id=%s AND status='APPLIED'
        """, (officer_notes, session.get('user_id'), loan_id))
        
        # Get loan details for schedule generation
        cur.execute("SELECT principal, term_months, interest_rate, loan_type FROM loans WHERE loan_id=%s", (loan_id,))
        loan = cur.fetchone()

        if loan:
            principal = Decimal(str(loan['principal']))
            term_months = int(loan['term_months'])
            interest_rate = Decimal(str(loan['interest_rate']))
            loan_type = loan['loan_type']

            if loan_type == 'SIMPLE':
                total_amount = principal + (
                    principal * (interest_rate / Decimal('100')) * (Decimal(term_months) / Decimal('12'))
                )
                emi_amount = (total_amount / Decimal(term_months)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
            else:
                monthly_rate = (interest_rate / Decimal('100')) / Decimal('12')
                if monthly_rate == 0:
                    emi_amount = (principal / Decimal(term_months)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
                else:
                    one_plus_r_pow_n = (Decimal('1') + monthly_rate) ** term_months
                    numerator = principal * monthly_rate * one_plus_r_pow_n
                    denominator = one_plus_r_pow_n - Decimal('1')
                    emi_amount = (numerator / denominator).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

            for i in range(1, term_months + 1):
                cur.execute(
                    f"""
                    INSERT INTO repayment_schedule (loan_id, due_date, emi_amount, status)
                    VALUES (%s, DATE_ADD(CURRENT_DATE(), INTERVAL {i} MONTH), %s, 'PENDING')
                    """,
                    (loan_id, str(emi_amount))
                )
    
    flash('Loan approved successfully!', 'success')
    return redirect(url_for('officer.dashboard'))


@officer_bp.route('/reject/<int:loan_id>', methods=['POST'])
@officer_required
def reject(loan_id: int):
    rejection_reason = request.form.get('rejection_reason', '').strip()
    
    if not rejection_reason:
        flash('Rejection reason is required', 'danger')
        return redirect(url_for('officer.review', loan_id=loan_id))
    
    with transaction() as cur:
        cur.execute("""
            UPDATE loans 
            SET status='REJECTED', 
                rejection_reason=%s,
                reviewed_at=NOW(),
                reviewed_by=%s
            WHERE loan_id=%s AND status='APPLIED'
        """, (rejection_reason, session.get('user_id'), loan_id))
    
    flash('Loan rejected', 'warning')
    return redirect(url_for('officer.dashboard'))



