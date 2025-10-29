-- ================================================
-- COMPLETE DATABASE SETUP FOR LOAN MANAGEMENT SYSTEM
-- Run this ENTIRE script in MySQL Workbench
-- ================================================

-- Drop existing database if you want a fresh start (OPTIONAL - UNCOMMENT IF NEEDED)
-- DROP DATABASE IF EXISTS loan_management;

-- Create database
CREATE DATABASE IF NOT EXISTS loan_management;
USE loan_management;

-- ================================================
-- 1️⃣ ROLES TABLE
-- ================================================
CREATE TABLE IF NOT EXISTS roles (
    role_id INT AUTO_INCREMENT PRIMARY KEY,
    role_name ENUM('BORROWER', 'LOAN_OFFICER', 'DISBURSEMENT_OFFICER', 'ACCOUNTANT', 'ADMIN') NOT NULL UNIQUE
);

-- Insert default roles
INSERT IGNORE INTO roles (role_id, role_name) VALUES 
(1, 'BORROWER'),
(2, 'LOAN_OFFICER'),
(3, 'DISBURSEMENT_OFFICER'),
(4, 'ACCOUNTANT'),
(5, 'ADMIN');

-- ================================================
-- 2️⃣ USERS TABLE
-- ================================================
CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role_id INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (role_id) REFERENCES roles(role_id)
);

-- ================================================
-- 3️⃣ BORROWERS TABLE
-- ================================================
CREATE TABLE IF NOT EXISTS borrowers (
    borrower_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT UNIQUE,
    dob DATE,
    phone VARCHAR(15) UNIQUE NOT NULL,
    address TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

-- ================================================
-- 4️⃣ LOANS TABLE
-- ================================================
CREATE TABLE IF NOT EXISTS loans (
    loan_id INT AUTO_INCREMENT PRIMARY KEY,
    borrower_id INT NOT NULL,
    principal DECIMAL(12,2) NOT NULL CHECK (principal > 0),
    interest_rate DECIMAL(5,2) NOT NULL CHECK (interest_rate >= 0),
    term_months INT NOT NULL,
    loan_type ENUM('SIMPLE', 'COMPOUND') DEFAULT 'SIMPLE',
    status ENUM('APPLIED', 'APPROVED', 'REJECTED', 'DISBURSED', 'CLOSED') DEFAULT 'APPLIED',
    disbursement_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (borrower_id) REFERENCES borrowers(borrower_id)
);

-- ================================================
-- 5️⃣ REPAYMENT SCHEDULE TABLE
-- ================================================
CREATE TABLE IF NOT EXISTS repayment_schedule (
    schedule_id INT AUTO_INCREMENT PRIMARY KEY,
    loan_id INT NOT NULL,
    due_date DATE NOT NULL,
    emi_amount DECIMAL(12,2) NOT NULL,
    principal_component DECIMAL(12,2),
    interest_component DECIMAL(12,2),
    outstanding_principal DECIMAL(12,2),
    status ENUM('PENDING', 'PAID', 'LATE') DEFAULT 'PENDING',
    paid_date DATE,
    FOREIGN KEY (loan_id) REFERENCES loans(loan_id)
);

-- ================================================
-- 6️⃣ REPAYMENTS TABLE
-- ================================================
CREATE TABLE IF NOT EXISTS repayments (
    repayment_id INT AUTO_INCREMENT PRIMARY KEY,
    schedule_id INT,
    loan_id INT,
    amount_paid DECIMAL(12,2) NOT NULL,
    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    payment_mode ENUM('CASH', 'ONLINE', 'BANK_TRANSFER') DEFAULT 'CASH',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (loan_id) REFERENCES loans(loan_id),
    FOREIGN KEY (schedule_id) REFERENCES repayment_schedule(schedule_id)
);

-- ================================================
-- 7️⃣ PENALTIES TABLE
-- ================================================
CREATE TABLE IF NOT EXISTS penalties (
    penalty_id INT AUTO_INCREMENT PRIMARY KEY,
    schedule_id INT,
    loan_id INT,
    penalty_amount DECIMAL(12,2) NOT NULL,
    applied_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    reason VARCHAR(255),
    FOREIGN KEY (loan_id) REFERENCES loans(loan_id),
    FOREIGN KEY (schedule_id) REFERENCES repayment_schedule(schedule_id)
);

-- ================================================
-- 8️⃣ LEDGER TABLE
-- ================================================
CREATE TABLE IF NOT EXISTS ledger (
    ledger_id INT AUTO_INCREMENT PRIMARY KEY,
    loan_id INT,
    borrower_id INT,
    entry_type ENUM('DISBURSEMENT', 'REPAYMENT', 'PENALTY') NOT NULL,
    amount DECIMAL(12,2) NOT NULL,
    entry_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    remarks VARCHAR(255),
    FOREIGN KEY (loan_id) REFERENCES loans(loan_id),
    FOREIGN KEY (borrower_id) REFERENCES borrowers(borrower_id)
);

-- ================================================
-- 9️⃣ CREATE INDEXES FOR PERFORMANCE
-- ================================================
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role_id);
CREATE INDEX idx_borrowers_user ON borrowers(user_id);
CREATE INDEX idx_loans_borrower ON loans(borrower_id);
CREATE INDEX idx_loans_status ON loans(status);
CREATE INDEX idx_schedule_loan ON repayment_schedule(loan_id);
CREATE INDEX idx_schedule_status ON repayment_schedule(status);
CREATE INDEX idx_repayments_loan ON repayments(loan_id);
CREATE INDEX idx_penalties_loan ON penalties(loan_id);
CREATE INDEX idx_ledger_loan ON ledger(loan_id);

-- ================================================
-- 🔟 VERIFY SETUP
-- ================================================
SELECT '✅ DATABASE SETUP COMPLETE!' AS status;

-- Show all tables
SHOW TABLES;

-- Show roles
SELECT * FROM roles;

-- Count records
SELECT 
    'roles' AS table_name, COUNT(*) AS record_count FROM roles
UNION ALL
SELECT 'users', COUNT(*) FROM users
UNION ALL
SELECT 'borrowers', COUNT(*) FROM borrowers
UNION ALL
SELECT 'loans', COUNT(*) FROM loans
UNION ALL
SELECT 'repayment_schedule', COUNT(*) FROM repayment_schedule
UNION ALL
SELECT 'repayments', COUNT(*) FROM repayments
UNION ALL
SELECT 'penalties', COUNT(*) FROM penalties
UNION ALL
SELECT 'ledger', COUNT(*) FROM ledger;

SELECT '✅ All tables created successfully! You can now run the Flask application.' AS message;
