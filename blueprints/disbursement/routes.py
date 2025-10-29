from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from functools import wraps
from db import get_connection, transaction

disbursement_bp = Blueprint('disbursement', __name__, template_folder='../../templates')


def disbursement_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if session.get('role_name') not in ('DISBURSEMENT_OFFICER', 'ADMIN'):
            flash('Access denied', 'danger')
            return redirect(url_for('index'))
        return view(*args, **kwargs)
    return wrapper


@disbursement_bp.route('/queue')
@disbursement_required
def queue():
    with get_connection() as cnx:
        cur = cnx.cursor(dictionary=True)
        cur.execute("""
            SELECT l.loan_id, u.name, l.principal, l.status 
            FROM loans l 
            JOIN borrowers b ON l.borrower_id = b.borrower_id 
            JOIN users u ON b.user_id = u.user_id 
            WHERE l.status='APPROVED' 
            ORDER BY l.created_at ASC
        """)
        loans = cur.fetchall()
        cur.close()
    return render_template('disbursement/disburse.html', loans=loans)


@disbursement_bp.route('/release/<int:loan_id>', methods=['POST'])
@disbursement_required
def release(loan_id: int):
    with transaction() as cur:
        # Update loan status and disbursement date
        cur.execute("UPDATE loans SET status='DISBURSED', disbursement_date=CURRENT_DATE() WHERE loan_id=%s AND status='APPROVED'", (loan_id,))
        
        # Create ledger entry
        cur.execute("""
            INSERT INTO ledger (loan_id, borrower_id, entry_type, amount, remarks) 
            SELECT loan_id, borrower_id, 'DISBURSEMENT', principal, 'Loan disbursed'
            FROM loans WHERE loan_id=%s
        """, (loan_id,))
    
    flash('Loan disbursed', 'success')
    return redirect(url_for('disbursement.queue'))



