-- ================================================
-- QUICK VIEW - Simple queries for each table
-- Run individual queries as needed in MySQL Workbench
-- ================================================

USE loan_management;

-- View all roles
SELECT * FROM roles;

-- View all users
SELECT * FROM users;

-- View all borrowers
SELECT * FROM borrowers;

-- View all loans
SELECT * FROM loans;

-- View repayment schedule
SELECT * FROM repayment_schedule;

-- View repayments
SELECT * FROM repayments;

-- View penalties
SELECT * FROM penalties;

-- View ledger
SELECT * FROM ledger;

-- ================================================
-- USEFUL JOINED QUERIES
-- ================================================

-- Users with their roles
SELECT 
    u.user_id,
    u.name,
    u.email,
    r.role_name,
    u.created_at
FROM users u
LEFT JOIN roles r ON u.role_id = r.role_id;

-- Borrowers with user info
SELECT 
    b.borrower_id,
    u.name,
    u.email,
    b.phone,
    b.dob,
    b.address
FROM borrowers b
JOIN users u ON b.user_id = u.user_id;

-- Loans with borrower names
SELECT 
    l.loan_id,
    u.name AS borrower_name,
    l.principal,
    l.interest_rate,
    l.term_months,
    l.loan_type,
    l.status,
    l.created_at
FROM loans l
JOIN borrowers b ON l.borrower_id = b.borrower_id
JOIN users u ON b.user_id = u.user_id
ORDER BY l.created_at DESC;

-- Repayment schedule with loan details
SELECT 
    rs.schedule_id,
    rs.loan_id,
    u.name AS borrower_name,
    rs.due_date,
    rs.emi_amount,
    rs.status,
    rs.paid_date
FROM repayment_schedule rs
JOIN loans l ON rs.loan_id = l.loan_id
JOIN borrowers b ON l.borrower_id = b.borrower_id
JOIN users u ON b.user_id = u.user_id
ORDER BY rs.due_date;
