#!/usr/bin/env python3
"""
Simple database setup script for Loan Management System
"""

import mysql.connector
from config import get_db_config

def setup_database():
    """Create database tables and insert default data"""
    db_config = get_db_config()
    
    try:
        # Connect to MySQL server
        connection = mysql.connector.connect(
            host=db_config['host'],
            user=db_config['user'],
            password=db_config['password'],
            auth_plugin=db_config['auth_plugin']
        )
        
        cursor = connection.cursor()
        
        # Create database
        cursor.execute("CREATE DATABASE IF NOT EXISTS loanmng")
        cursor.execute("USE loanmng")
        
        # Create tables
        tables_sql = [
            """CREATE TABLE IF NOT EXISTS roles (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(50) NOT NULL UNIQUE,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )""",
            
            """CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                full_name VARCHAR(100) NOT NULL,
                email VARCHAR(100) NOT NULL UNIQUE,
                password_hash VARCHAR(255) NOT NULL,
                role_id INT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                FOREIGN KEY (role_id) REFERENCES roles(id)
            )""",
            
            """CREATE TABLE IF NOT EXISTS borrowers (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                phone VARCHAR(20),
                address TEXT,
                employment_status VARCHAR(50),
                monthly_income DECIMAL(15,2),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )""",
            
            """CREATE TABLE IF NOT EXISTS loans (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                amount DECIMAL(15,2) NOT NULL,
                term_months INT NOT NULL,
                interest_rate DECIMAL(7,4) NOT NULL,
                interest_type ENUM('FLAT', 'REDUCING') NOT NULL,
                status ENUM('PENDING', 'APPROVED', 'REJECTED', 'DISBURSED', 'CLOSED') DEFAULT 'PENDING',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )""",
            
            """CREATE TABLE IF NOT EXISTS repayment_schedule (
                id INT AUTO_INCREMENT PRIMARY KEY,
                loan_id INT NOT NULL,
                installment_no INT NOT NULL,
                due_date DATE NOT NULL,
                amount_due DECIMAL(15,2) NOT NULL,
                status ENUM('DUE', 'PAID', 'LATE') DEFAULT 'DUE',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (loan_id) REFERENCES loans(id)
            )""",
            
            """CREATE TABLE IF NOT EXISTS repayments (
                id INT AUTO_INCREMENT PRIMARY KEY,
                loan_id INT NOT NULL,
                schedule_id INT NOT NULL,
                amount DECIMAL(15,2) NOT NULL,
                method ENUM('CASH', 'BANK_TRANSFER', 'CARD') NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (loan_id) REFERENCES loans(id),
                FOREIGN KEY (schedule_id) REFERENCES repayment_schedule(id)
            )""",
            
            """CREATE TABLE IF NOT EXISTS penalties (
                id INT AUTO_INCREMENT PRIMARY KEY,
                loan_id INT NOT NULL,
                schedule_id INT,
                amount DECIMAL(15,2) NOT NULL,
                reason VARCHAR(255),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (loan_id) REFERENCES loans(id),
                FOREIGN KEY (schedule_id) REFERENCES repayment_schedule(id)
            )""",
            
            """CREATE TABLE IF NOT EXISTS ledger (
                id INT AUTO_INCREMENT PRIMARY KEY,
                loan_id INT NOT NULL,
                entry_type ENUM('DISBURSEMENT', 'REPAYMENT', 'PENALTY') NOT NULL,
                amount DECIMAL(15,2) NOT NULL,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (loan_id) REFERENCES loans(id)
            )"""
        ]
        
        for sql in tables_sql:
            print(f"Creating table...")
            cursor.execute(sql)
        
        # Insert default roles
        roles_sql = """INSERT IGNORE INTO roles (name, description) VALUES 
            ('Borrower', 'Can apply for loans and make repayments'),
            ('Loan Officer', 'Can approve or reject loan applications'),
            ('Disbursement Officer', 'Can disburse approved loans'),
            ('Accountant', 'Can view reports and manage finances'),
            ('Admin', 'Full system access')"""
        
        cursor.execute(roles_sql)
        connection.commit()
        
        print("✅ Database setup completed successfully!")
        
        # Verify tables were created
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        print(f"📋 Created tables: {[table[0] for table in tables]}")
        
        # Check roles
        cursor.execute("SELECT * FROM roles")
        roles = cursor.fetchall()
        print(f"👥 Roles: {[role[1] for role in roles]}")
        
    except mysql.connector.Error as err:
        print(f"❌ Database error: {err}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    finally:
        if 'connection' in locals() and connection.is_connected():
            cursor.close()
            connection.close()
            print("🔌 Database connection closed")
    
    return True

if __name__ == "__main__":
    print("🚀 Setting up Loan Management System Database...")
    success = setup_database()
    if success:
        print("🎉 Setup complete! You can now run the Flask app.")
    else:
        print("💥 Setup failed. Please check the error messages above.")



