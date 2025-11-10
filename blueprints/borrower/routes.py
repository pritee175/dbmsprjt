from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app, jsonify
from functools import wraps
from db import get_connection, transaction
from werkzeug.utils import secure_filename
import os
import math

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


@borrower_bp.route('/emi-calculator')
@borrower_required
def emi_calculator():
    """EMI Calculator Page"""
    return render_template('borrower/emi_calculator.html')


@borrower_bp.route('/calculate-emi', methods=['POST'])
@borrower_required
def calculate_emi():
    """Calculate EMI based on inputs"""
    data = request.get_json()
    
    try:
        principal = float(data.get('principal', 0))
        rate_annual = float(data.get('rate', 0))
        tenure_months = int(data.get('tenure', 0))
        interest_type = data.get('interest_type', 'compound')
        
        # Monthly interest rate
        rate_monthly = rate_annual / (12 * 100)
        
        if interest_type == 'simple':
            # Simple Interest Calculation
            total_interest = (principal * rate_annual * tenure_months) / (12 * 100)
            total_amount = principal + total_interest
            emi = total_amount / tenure_months
        else:
            # Compound Interest (EMI Formula)
            if rate_monthly > 0:
                emi = principal * rate_monthly * math.pow(1 + rate_monthly, tenure_months) / (math.pow(1 + rate_monthly, tenure_months) - 1)
            else:
                emi = principal / tenure_months
            total_amount = emi * tenure_months
            total_interest = total_amount - principal
        
        return jsonify({
            'emi': round(emi, 2),
            'total_interest': round(total_interest, 2),
            'total_amount': round(total_amount, 2),
            'principal': principal
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@borrower_bp.route('/eligibility-estimator')
@borrower_required
def eligibility_estimator():
    """Loan Eligibility Estimator Page"""
    return render_template('borrower/eligibility_estimator.html')


@borrower_bp.route('/calculate-eligibility', methods=['POST'])
@borrower_required
def calculate_eligibility():
    """Calculate loan eligibility based on income and expenses"""
    data = request.get_json()
    
    try:
        monthly_income = float(data.get('monthly_income', 0))
        monthly_expenses = float(data.get('monthly_expenses', 0))
        credit_score = int(data.get('credit_score', 300))
        existing_emis = float(data.get('existing_emis', 0))
        employment_type = data.get('employment_type', 'salaried')
        
        # Calculate disposable income
        disposable_income = monthly_income - monthly_expenses - existing_emis
        
        # FOIR (Fixed Obligation to Income Ratio) - typically 50-60%
        foir_limit = monthly_income * 0.5
        available_for_emi = min(disposable_income, foir_limit)
        
        # Credit score multiplier
        if credit_score >= 750:
            score_multiplier = 1.0  # Excellent
            eligibility_status = "Excellent"
            interest_rate = 10.5
        elif credit_score >= 700:
            score_multiplier = 0.85  # Good
            eligibility_status = "Good"
            interest_rate = 11.5
        elif credit_score >= 650:
            score_multiplier = 0.7  # Fair
            eligibility_status = "Fair"
            interest_rate = 12.5
        else:
            score_multiplier = 0.5  # Poor
            eligibility_status = "Poor"
            interest_rate = 14.0
        
        # Employment type multiplier
        if employment_type == 'salaried':
            emp_multiplier = 1.0
        elif employment_type == 'self_employed':
            emp_multiplier = 0.85
        else:
            emp_multiplier = 0.7
        
        # Calculate maximum EMI borrower can afford
        max_affordable_emi = available_for_emi * score_multiplier * emp_multiplier
        
        # Calculate maximum loan amount (assuming 12, 24, 36, 60 months tenure)
        def calculate_loan_amount(emi, rate, months):
            rate_monthly = rate / (12 * 100)
            if rate_monthly > 0:
                loan_amount = emi * (math.pow(1 + rate_monthly, months) - 1) / (rate_monthly * math.pow(1 + rate_monthly, months))
            else:
                loan_amount = emi * months
            return round(loan_amount, 2)
        
        loan_options = {
            '12_months': calculate_loan_amount(max_affordable_emi, interest_rate, 12),
            '24_months': calculate_loan_amount(max_affordable_emi, interest_rate, 24),
            '36_months': calculate_loan_amount(max_affordable_emi, interest_rate, 36),
            '60_months': calculate_loan_amount(max_affordable_emi, interest_rate, 60)
        }
        
        # Recommended loan amount (24 months tenure as default)
        recommended_amount = loan_options['24_months']
        
        # Determine approval probability
        if credit_score >= 750 and available_for_emi > 5000:
            approval_probability = "Very High (90-95%)"
        elif credit_score >= 700 and available_for_emi > 3000:
            approval_probability = "High (75-85%)"
        elif credit_score >= 650 and available_for_emi > 2000:
            approval_probability = "Moderate (50-70%)"
        else:
            approval_probability = "Low (30-50%)"
        
        return jsonify({
            'max_affordable_emi': round(max_affordable_emi, 2),
            'recommended_amount': recommended_amount,
            'eligibility_status': eligibility_status,
            'approval_probability': approval_probability,
            'interest_rate': interest_rate,
            'loan_options': loan_options,
            'disposable_income': round(disposable_income, 2),
            'credit_score_impact': f"{score_multiplier * 100}%"
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400
