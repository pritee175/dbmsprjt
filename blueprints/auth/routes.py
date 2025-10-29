from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from db import get_connection, transaction

auth_bp = Blueprint('auth', __name__, template_folder='../../templates')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        with get_connection() as cnx:
            cur = cnx.cursor(dictionary=True)
            cur.execute("SELECT u.user_id, u.password_hash, r.role_name FROM users u JOIN roles r ON u.role_id = r.role_id WHERE u.email=%s", (email,))
            user = cur.fetchone()
            cur.close()
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['user_id']
            session['role_name'] = user['role_name']
            session.permanent = True
            flash('Logged in successfully', 'success')
            return redirect(url_for('index'))
        flash('Invalid credentials', 'danger')
    return render_template('auth/login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        full_name = request.form.get('full_name')
        email = request.form.get('email')
        password = request.form.get('password')
        phone = request.form.get('phone', '0000000000')  # Get phone from form or use default
        selected_role = (request.form.get('role') or 'BORROWER').upper()
        # Allow open self-registration for these roles only
        allowed_roles = {'BORROWER', 'LOAN_OFFICER', 'DISBURSEMENT_OFFICER', 'ACCOUNTANT'}
        role = selected_role if selected_role in allowed_roles else 'BORROWER'
        password_hash = generate_password_hash(password)
        with transaction() as cur:
            cur.execute("SELECT role_id FROM roles WHERE role_name=%s", (role,))
            role_row = cur.fetchone()
            if not role_row:
                raise ValueError('Role BORROWER not found. Please seed roles table.')
            role_id = role_row['role_id']
            
            # Insert user
            cur.execute("INSERT INTO users (name, email, password_hash, role_id) VALUES (%s, %s, %s, %s)",
                        (full_name, email, password_hash, role_id))
            
            # Get the newly created user_id
            user_id = cur.lastrowid
            
            # Automatically create borrower profile for BORROWER role
            if role == 'BORROWER':
                cur.execute("INSERT INTO borrowers (user_id, phone) VALUES (%s, %s)",
                            (user_id, phone))
        flash(f'Registration successful as {role}. Please log in.', 'success')
        return redirect(url_for('auth.login'))
    return render_template('auth/register.html')


@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('Logged out', 'info')
    return redirect(url_for('auth.login'))



