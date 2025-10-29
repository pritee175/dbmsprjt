-- ================================================
-- VIEW ALL TABLES IN LOAN MANAGEMENT DATABASE
-- Run this script in MySQL Workbench to view all data
-- ================================================

USE loan_management;

-- ================================================
-- 1. ROLES TABLE
-- ================================================
SELECT '========== ROLES TABLE ==========' AS '';
SELECT * FROM roles;
SELECT CONCAT('Total Roles: ', COUNT(*)) AS summary FROM roles;

-- ================================================
-- 2. USERS TABLE
-- ================================================
SELECT '========== USERS TABLE ==========' AS '';
SELECT 
    u.user_id,
    u.name,
    u.email,
    r.role_name,
    u.created_at
FROM users u
LEFT JOIN roles r ON u.role_id = r.role_id
ORDER BY u.user_id;
SELECT CONCAT('Total Users: ', COUNT(*)) AS summary FROM users;

-- ================================================
-- 3. BORROWERS TABLE
-- ================================================
SELECT '========== BORROWERS TABLE ==========' AS '';
SELECT 
    b.borrower_id,
    b.user_id,
    u.name AS borrower_name,
    b.phone,
    b.dob,
    b.address,
    b.created_at
FROM borrowers b
LEFT JOIN users u ON b.user_id = u.user_id
ORDER BY b.borrower_id;
SELECT CONCAT('Total Borrowers: ', COUNT(*)) AS summary FROM borrowers;

-- ================================================
-- 4. LOANS TABLE
-- ================================================
SELECT '========== LOANS TABLE ==========' AS '';
SELECT 
    l.loan_id,
    l.borrower_id,
    u.name AS borrower_name,
    l.principal,
    l.interest_rate,
    l.term_months,
    l.loan_type,
    l.status,
    l.disbursement_date,
    l.created_at
FROM loans l
LEFT JOIN borrowers b ON l.borrower_id = b.borrower_id
LEFT JOIN users u ON b.user_id = u.user_id
ORDER BY l.loan_id;
SELECT CONCAT('Total Loans: ', COUNT(*)) AS summary FROM loans;

-- ================================================
-- 5. REPAYMENT SCHEDULE TABLE
-- ================================================
SELECT '========== REPAYMENT SCHEDULE TABLE ==========' AS '';
SELECT 
    rs.schedule_id,
    rs.loan_id,
    rs.due_date,
    rs.emi_amount,
    rs.principal_component,
    rs.interest_component,
    rs.outstanding_principal,
    rs.status,
    rs.paid_date
FROM repayment_schedule rs
ORDER BY rs.loan_id, rs.due_date;
SELECT CONCAT('Total Schedules: ', COUNT(*)) AS summary FROM repayment_schedule;

-- ================================================
-- 6. REPAYMENTS TABLE
-- ================================================
SELECT '========== REPAYMENTS TABLE ==========' AS '';
SELECT 
    r.repayment_id,
    r.schedule_id,
    r.loan_id,
    r.amount_paid,
    r.payment_date,
    r.payment_mode,
    r.created_at
FROM repayments r
ORDER BY r.repayment_id;
SELECT CONCAT('Total Repayments: ', COUNT(*)) AS summary FROM repayments;

-- ================================================
-- 7. PENALTIES TABLE
-- ================================================
SELECT '========== PENALTIES TABLE ==========' AS '';
SELECT 
    p.penalty_id,
    p.schedule_id,
    p.loan_id,
    p.penalty_amount,
    p.applied_date,
    p.reason
FROM penalties p
ORDER BY p.penalty_id;
SELECT CONCAT('Total Penalties: ', COUNT(*)) AS summary FROM penalties;

-- ================================================
-- 8. LEDGER TABLE
-- ================================================
SELECT '========== LEDGER TABLE ==========' AS '';
SELECT 
    l.ledger_id,
    l.loan_id,
    l.borrower_id,
    l.entry_type,
    l.amount,
    l.entry_date,
    l.remarks
FROM ledger l
ORDER BY l.ledger_id;
SELECT CONCAT('Total Ledger Entries: ', COUNT(*)) AS summary FROM ledger;

-- ================================================
-- SUMMARY STATISTICS
-- ================================================
SELECT '========== DATABASE SUMMARY ==========' AS '';
SELECT 
    (SELECT COUNT(*) FROM roles) AS total_roles,
    (SELECT COUNT(*) FROM users) AS total_users,
    (SELECT COUNT(*) FROM borrowers) AS total_borrowers,
    (SELECT COUNT(*) FROM loans) AS total_loans,
    (SELECT COUNT(*) FROM repayment_schedule) AS total_schedules,
    (SELECT COUNT(*) FROM repayments) AS total_repayments,
    (SELECT COUNT(*) FROM penalties) AS total_penalties,
    (SELECT COUNT(*) FROM ledger) AS total_ledger_entries;

-- ================================================
-- CHECK FOR USERS WITHOUT BORROWER PROFILES
-- ================================================
SELECT '========== USERS WITHOUT BORROWER PROFILES ==========' AS '';
SELECT 
    u.user_id,
    u.name,
    u.email,
    r.role_name,
    'MISSING BORROWER PROFILE ❌' AS issue
FROM users u
JOIN roles r ON u.role_id = r.role_id
LEFT JOIN borrowers b ON u.user_id = b.user_id
WHERE r.role_name = 'BORROWER' AND b.borrower_id IS NULL;
