from flask import Flask
from flask import render_template
from flask import redirect, url_for
from flask import session
from datetime import timedelta
import os

# Local modules
from config import get_db_config
from db import init_connection_pool


def create_app() -> Flask:
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'change-this-secret-in-production'
    app.permanent_session_lifetime = timedelta(hours=6)
    # Upload config
    app.config['UPLOAD_FOLDER'] = os.path.join('static', 'uploads')
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB
    app.config['ALLOWED_EXTENSIONS'] = {'pdf', 'png', 'jpg', 'jpeg'}

    # Initialize MySQL connection pool
    db_config = get_db_config()
    init_connection_pool(db_config)

    # Create uploads folder
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Ensure loan_documents table exists
    from db import get_connection
    with get_connection() as cnx:
        cur = cnx.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS loan_documents (
              document_id INT AUTO_INCREMENT PRIMARY KEY,
              loan_id INT NOT NULL,
              file_name VARCHAR(255) NOT NULL,
              file_path VARCHAR(255) NOT NULL,
              content_type VARCHAR(100),
              uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
              FOREIGN KEY (loan_id) REFERENCES loans(loan_id)
            )
            """
        )
        cur.close()

    # Register blueprints
    from blueprints.auth.routes import auth_bp
    from blueprints.borrower.routes import borrower_bp
    from blueprints.officer.routes import officer_bp
    from blueprints.disbursement.routes import disbursement_bp
    from blueprints.admin.routes import admin_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(borrower_bp, url_prefix='/borrower')
    app.register_blueprint(officer_bp, url_prefix='/officer')
    app.register_blueprint(disbursement_bp, url_prefix='/disbursement')
    app.register_blueprint(admin_bp, url_prefix='/admin')

    @app.route('/')
    def index():
        if 'user_id' in session:
            role = session.get('role_name', 'BORROWER')
            # Redirect to role-specific landing pages
            if role == 'BORROWER':
                return redirect(url_for('borrower.dashboard'))
            if role == 'LOAN_OFFICER':
                return redirect(url_for('officer.dashboard'))
            if role == 'DISBURSEMENT_OFFICER':
                return redirect(url_for('disbursement.queue'))
            if role in ('ADMIN', 'ACCOUNTANT'):
                return redirect(url_for('admin.reports'))
            # Fallback
            return redirect(url_for('auth.login'))
        return redirect(url_for('auth.login'))

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)


