from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from functools import wraps
from db import get_connection

admin_bp = Blueprint('admin', __name__, template_folder='../../templates')


def admin_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if session.get('role_name') not in ('ADMIN', 'ACCOUNTANT'):
            flash('Access denied', 'danger')
            return redirect(url_for('index'))
        return view(*args, **kwargs)
    return wrapper


@admin_bp.route('/reports')
@admin_required
def reports():
    with get_connection() as cnx:
        cur = cnx.cursor(dictionary=True)
        # Overdue EMIs
        cur.execute("""
            SELECT rs.schedule_id, rs.loan_id, rs.due_date, rs.emi_amount, rs.status,
                   u.name
            FROM repayment_schedule rs
            JOIN loans l ON rs.loan_id = l.loan_id
            JOIN borrowers b ON l.borrower_id = b.borrower_id
            JOIN users u ON b.user_id = u.user_id
            WHERE rs.status IN ('PENDING','LATE') AND rs.due_date < CURRENT_DATE()
            ORDER BY rs.due_date ASC
        """)
        overdue = cur.fetchall()

        # Outstanding loans (DISBURSED and not CLOSED)
        cur.execute("SELECT loan_id, principal, status FROM loans WHERE status IN ('DISBURSED','APPROVED')")
        outstanding = cur.fetchall()

        # Penalties applied
        cur.execute("SELECT penalty_id, loan_id, penalty_amount, reason, applied_date FROM penalties ORDER BY applied_date DESC LIMIT 100")
        penalties = cur.fetchall()

        # Closed loans
        cur.execute("SELECT loan_id, principal, status FROM loans WHERE status='CLOSED' ORDER BY created_at DESC LIMIT 100")
        closed = cur.fetchall()
        cur.close()
    return render_template('admin/reports.html', overdue=overdue, outstanding=outstanding, penalties=penalties, closed=closed)


@admin_bp.route('/maintenance/run', methods=['POST'])
@admin_required
def run_maintenance():
    """Mark overdue schedules late, apply penalties once, and close cleared loans."""
    with get_connection() as cnx:
        cur = cnx.cursor()
        try:
            # 1) Mark overdue PENDING schedules as LATE
            cur.execute(
                """
                UPDATE repayment_schedule
                SET status = 'LATE'
                WHERE status = 'PENDING' AND due_date < CURRENT_DATE()
                """
            )

            # 2) Apply penalty for schedules now LATE without an existing penalty
            # Fixed penalty 100.00; adjust as needed
            cur.execute(
                """
                INSERT INTO penalties (schedule_id, loan_id, penalty_amount, reason)
                SELECT rs.schedule_id, rs.loan_id, 100.00, 'Late payment fee'
                FROM repayment_schedule rs
                LEFT JOIN penalties p ON p.schedule_id = rs.schedule_id
                WHERE rs.status = 'LATE' AND p.schedule_id IS NULL
                """
            )

            # 3) Ledger entries for newly applied penalties
            cur.execute(
                """
                INSERT INTO ledger (loan_id, borrower_id, entry_type, amount, remarks)
                SELECT p.loan_id, l.borrower_id, 'PENALTY', p.penalty_amount, 'Late payment fee'
                FROM penalties p
                JOIN loans l ON l.loan_id = p.loan_id
                LEFT JOIN (
                  SELECT loan_id, schedule_id, COUNT(*) AS cnt
                  FROM ledger
                  WHERE entry_type = 'PENALTY'
                  GROUP BY loan_id, schedule_id
                ) led ON led.loan_id = p.loan_id AND led.schedule_id = p.schedule_id
                WHERE led.cnt IS NULL
                """
            )

            # 4) Close loans where all schedules are PAID
            cur.execute(
                """
                UPDATE loans l
                SET l.status = 'CLOSED'
                WHERE l.status IN ('DISBURSED','APPROVED')
                  AND NOT EXISTS (
                    SELECT 1 FROM repayment_schedule rs
                    WHERE rs.loan_id = l.loan_id AND rs.status <> 'PAID'
                  )
                """
            )

            cnx.commit()
            flash('Maintenance completed.', 'success')
        except Exception:
            cnx.rollback()
            raise
        finally:
            cur.close()
    return redirect(url_for('admin.reports'))


@admin_bp.route('/tables')
@admin_required
def view_tables():
    """View all database tables"""
    tables = ['users', 'roles', 'borrowers', 'loans', 'repayment_schedule', 
              'repayments', 'penalties', 'ledger']
    return render_template('admin/tables.html', tables=tables)


@admin_bp.route('/tables/<table_name>')
@admin_required
def view_table_data(table_name):
    """View data from a specific table"""
    # Whitelist of allowed tables for security
    allowed_tables = ['users', 'roles', 'borrowers', 'loans', 'repayment_schedule', 
                      'repayments', 'penalties', 'ledger']
    
    if table_name not in allowed_tables:
        flash('Invalid table name', 'danger')
        return redirect(url_for('admin.view_tables'))
    
    with get_connection() as cnx:
        cur = cnx.cursor(dictionary=True)
        
        # Get column names
        cur.execute(f"SHOW COLUMNS FROM {table_name}")
        columns = [col['Field'] for col in cur.fetchall()]
        
        # Get table data
        cur.execute(f"SELECT * FROM {table_name}")
        rows = cur.fetchall()
        cur.close()
    
    return render_template('admin/table_data.html', 
                         table_name=table_name, 
                         columns=columns, 
                         rows=rows)



