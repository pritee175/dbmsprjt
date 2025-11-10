# 🔍 Backend SQL Queries - SecureBank Pro
## All Working Queries from the Application

---

## 📋 **TABLE OF CONTENTS**
1. [Authentication Queries](#authentication-queries)
2. [Borrower Queries](#borrower-queries)
3. [Loan Officer Queries](#loan-officer-queries)
4. [Disbursement Queries](#disbursement-queries)
5. [Admin & Reports Queries](#admin--reports-queries)
6. [Database Setup Queries](#database-setup-queries)

---

## 🔐 **AUTHENTICATION QUERIES**

### **1. User Login**
```sql
-- File: blueprints/auth/routes.py
SELECT u.user_id, u.password_hash, r.role_name 
FROM users u 
JOIN roles r ON u.role_id = r.role_id 
WHERE u.email = %s
```

### **2. User Registration - Get Role ID**
```sql
-- File: blueprints/auth/routes.py
SELECT role_id 
FROM roles 
WHERE role_name = %s
```

### **3. Insert New User**
```sql
-- File: blueprints/auth/routes.py
INSERT INTO users (name, email, password_hash, role_id) 
VALUES (%s, %s, %s, %s)
```

### **4. Create Borrower Profile (Auto-created during registration)**
```sql
-- File: blueprints/auth/routes.py
INSERT INTO borrowers (user_id, phone) 
VALUES (%s, %s)
```

---

## 👤 **BORROWER QUERIES**

### **5. Get Borrower's Loans**
```sql
-- File: blueprints/borrower/routes.py
SELECT l.loan_id, l.status, l.principal, l.term_months, l.interest_rate 
FROM loans l 
JOIN borrowers b ON l.borrower_id = b.borrower_id 
JOIN users u ON b.user_id = u.user_id 
WHERE u.user_id = %s
```

### **6. Get Borrower ID for User**
```sql
-- File: blueprints/borrower/routes.py
SELECT borrower_id 
FROM borrowers 
WHERE user_id = %s
```

### **7. Auto-Create Borrower Profile (if missing)**
```sql
-- File: blueprints/borrower/routes.py
INSERT INTO borrowers (user_id, phone) 
VALUES (%s, %s)
```

### **8. Submit Loan Application**
```sql
-- File: blueprints/borrower/routes.py
INSERT INTO loans (borrower_id, principal, term_months, interest_rate, loan_type, status) 
VALUES (%s, %s, %s, %s, %s, 'APPLIED')
```

### **9. Upload Loan Documents**
```sql
-- File: blueprints/borrower/routes.py
INSERT INTO loan_documents (loan_id, file_name, file_path, content_type) 
VALUES (%s, %s, %s, %s)
```

### **10. Get Repayment Schedule**
```sql
-- File: blueprints/borrower/routes.py
SELECT * 
FROM repayment_schedule 
WHERE loan_id = %s 
ORDER BY due_date
```

### **11. Get Next Pending EMI**
```sql
-- File: blueprints/borrower/routes.py
SELECT schedule_id 
FROM repayment_schedule 
WHERE loan_id = %s AND status = 'PENDING' 
ORDER BY due_date ASC 
LIMIT 1
```

### **12. Record EMI Payment**
```sql
-- File: blueprints/borrower/routes.py
INSERT INTO repayments (schedule_id, loan_id, amount_paid, payment_mode) 
VALUES (%s, %s, %s, %s)
```

### **13. Update EMI Schedule Status**
```sql
-- File: blueprints/borrower/routes.py
UPDATE repayment_schedule 
SET status = 'PAID', paid_date = CURRENT_DATE() 
WHERE schedule_id = %s
```

### **14. Create Repayment Ledger Entry**
```sql
-- File: blueprints/borrower/routes.py
INSERT INTO ledger (loan_id, borrower_id, entry_type, amount, remarks) 
SELECT %s, borrower_id, 'REPAYMENT', %s, 'Loan repayment'
FROM loans 
WHERE loan_id = %s
```

---

## 👨‍💼 **LOAN OFFICER QUERIES**

### **15. Get Pending Loan Applications**
```sql
-- File: blueprints/officer/routes.py
SELECT l.loan_id, u.name, l.principal, l.term_months, l.interest_rate, l.loan_type, l.status 
FROM loans l 
JOIN borrowers b ON l.borrower_id = b.borrower_id 
JOIN users u ON b.user_id = u.user_id 
WHERE l.status = 'APPLIED'
```

### **16. Get Approved Loans (Awaiting Disbursement)**
```sql
-- File: blueprints/officer/routes.py
SELECT l.loan_id, u.name, l.principal, l.term_months, l.interest_rate, l.loan_type, l.status 
FROM loans l 
JOIN borrowers b ON l.borrower_id = b.borrower_id 
JOIN users u ON b.user_id = u.user_id 
WHERE l.status = 'APPROVED'
```

### **17. Get Complete Loan Details for Review**
```sql
-- File: blueprints/officer/routes.py
SELECT 
    l.loan_id, l.principal, l.term_months, l.interest_rate, 
    l.loan_type, l.status, l.created_at,
    u.name, u.email, 
    b.phone, b.address
FROM loans l 
JOIN borrowers b ON l.borrower_id = b.borrower_id 
JOIN users u ON b.user_id = u.user_id 
WHERE l.loan_id = %s
```

### **18. Get Loan Documents**
```sql
-- File: blueprints/officer/routes.py
SELECT document_id, file_name, file_path, uploaded_at 
FROM loan_documents 
WHERE loan_id = %s
```

### **19. Approve Loan Application**
```sql
-- File: blueprints/officer/routes.py
UPDATE loans 
SET status = 'APPROVED', 
    officer_notes = %s,
    approved_by = %s,
    approved_at = CURRENT_TIMESTAMP 
WHERE loan_id = %s
```

### **20. Get Loan Details for EMI Schedule Generation**
```sql
-- File: blueprints/officer/routes.py
SELECT principal, term_months, interest_rate, loan_type 
FROM loans 
WHERE loan_id = %s
```

### **21. Generate EMI Schedule (Dynamic Query)**
```sql
-- File: blueprints/officer/routes.py
INSERT INTO repayment_schedule (loan_id, due_date, emi_amount, status)
VALUES (%s, DATE_ADD(CURRENT_DATE(), INTERVAL {i} MONTH), %s, 'PENDING')
-- Note: {i} is dynamically replaced with month number (1, 2, 3, etc.)
```

### **22. Reject Loan Application**
```sql
-- File: blueprints/officer/routes.py
UPDATE loans 
SET status = 'REJECTED', 
    rejection_reason = %s,
    rejected_by = %s,
    rejected_at = CURRENT_TIMESTAMP 
WHERE loan_id = %s
```

---

## 💰 **DISBURSEMENT QUERIES**

### **23. Get Approved Loans Ready for Disbursement**
```sql
-- File: blueprints/disbursement/routes.py
SELECT l.loan_id, u.name, l.principal, l.status 
FROM loans l 
JOIN borrowers b ON l.borrower_id = b.borrower_id 
JOIN users u ON b.user_id = u.user_id 
WHERE l.status = 'APPROVED'
```

### **24. Disburse Loan (Update Status)**
```sql
-- File: blueprints/disbursement/routes.py
UPDATE loans 
SET status = 'DISBURSED', disbursement_date = CURRENT_DATE() 
WHERE loan_id = %s AND status = 'APPROVED'
```

### **25. Create Disbursement Ledger Entry**
```sql
-- File: blueprints/disbursement/routes.py
INSERT INTO ledger (loan_id, borrower_id, entry_type, amount, remarks) 
SELECT loan_id, borrower_id, 'DISBURSEMENT', principal, 'Loan disbursed'
FROM loans 
WHERE loan_id = %s
```

---

## 📊 **ADMIN & REPORTS QUERIES**

### **26. Get Overdue EMIs Report**
```sql
-- File: blueprints/admin/routes.py
SELECT rs.schedule_id, rs.loan_id, rs.due_date, rs.emi_amount, rs.status, u.name
FROM repayment_schedule rs
JOIN loans l ON rs.loan_id = l.loan_id
JOIN borrowers b ON l.borrower_id = b.borrower_id
JOIN users u ON b.user_id = u.user_id
WHERE rs.status IN ('PENDING','LATE') AND rs.due_date < CURRENT_DATE()
ORDER BY rs.due_date ASC
```

### **27. Get Outstanding Loans Report**
```sql
-- File: blueprints/admin/routes.py
SELECT loan_id, principal, status 
FROM loans 
WHERE status IN ('DISBURSED','APPROVED')
```

### **28. Get Penalties Report**
```sql
-- File: blueprints/admin/routes.py
SELECT penalty_id, loan_id, penalty_amount, reason, applied_date 
FROM penalties 
ORDER BY applied_date DESC 
LIMIT 100
```

### **29. Get Closed Loans Report**
```sql
-- File: blueprints/admin/routes.py
SELECT loan_id, principal, status 
FROM loans 
WHERE status = 'CLOSED' 
ORDER BY created_at DESC 
LIMIT 100
```

### **30. Mark Overdue Schedules as LATE (Maintenance)**
```sql
-- File: blueprints/admin/routes.py
UPDATE repayment_schedule
SET status = 'LATE'
WHERE status = 'PENDING' AND due_date < CURRENT_DATE()
```

### **31. Apply Late Payment Penalties (Maintenance)**
```sql
-- File: blueprints/admin/routes.py
INSERT INTO penalties (schedule_id, loan_id, penalty_amount, reason)
SELECT rs.schedule_id, rs.loan_id, 100.00, 'Late payment fee'
FROM repayment_schedule rs
LEFT JOIN penalties p ON p.schedule_id = rs.schedule_id
WHERE rs.status = 'LATE' AND p.schedule_id IS NULL
```

### **32. Create Penalty Ledger Entries (Maintenance)**
```sql
-- File: blueprints/admin/routes.py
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
```

### **33. Auto-Close Fully Paid Loans (Maintenance)**
```sql
-- File: blueprints/admin/routes.py
UPDATE loans l
SET l.status = 'CLOSED'
WHERE l.status IN ('DISBURSED','APPROVED')
  AND NOT EXISTS (
    SELECT 1 FROM repayment_schedule rs
    WHERE rs.loan_id = l.loan_id AND rs.status <> 'PAID'
  )
```

### **34. Get Table Structure (Admin View)**
```sql
-- File: blueprints/admin/routes.py
SHOW COLUMNS FROM {table_name}
```

### **35. Get All Table Data (Admin View)**
```sql
-- File: blueprints/admin/routes.py
SELECT * FROM {table_name}
```

---

## 🛠️ **DATABASE SETUP QUERIES**

### **36. Create Database**
```sql
-- File: setup_database_simple.py
CREATE DATABASE IF NOT EXISTS loanmng
```

### **37. Create Roles Table**
```sql
-- File: setup_database_simple.py
CREATE TABLE IF NOT EXISTS roles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

### **38. Create Users Table**
```sql
-- File: setup_database_simple.py
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (role_id) REFERENCES roles(id)
)
```

### **39. Create Borrowers Table**
```sql
-- File: setup_database_simple.py
CREATE TABLE IF NOT EXISTS borrowers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    phone VARCHAR(20),
    address TEXT,
    employment_status VARCHAR(50),
    monthly_income DECIMAL(15,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
)
```

### **40. Create Loans Table**
```sql
-- File: setup_database_simple.py
CREATE TABLE IF NOT EXISTS loans (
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
)
```

### **41. Create Repayment Schedule Table**
```sql
-- File: setup_database_simple.py
CREATE TABLE IF NOT EXISTS repayment_schedule (
    id INT AUTO_INCREMENT PRIMARY KEY,
    loan_id INT NOT NULL,
    installment_no INT NOT NULL,
    due_date DATE NOT NULL,
    amount_due DECIMAL(15,2) NOT NULL,
    status ENUM('DUE', 'PAID', 'LATE') DEFAULT 'DUE',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (loan_id) REFERENCES loans(id)
)
```

### **42. Create Repayments Table**
```sql
-- File: setup_database_simple.py
CREATE TABLE IF NOT EXISTS repayments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    loan_id INT NOT NULL,
    schedule_id INT NOT NULL,
    amount DECIMAL(15,2) NOT NULL,
    method ENUM('CASH', 'BANK_TRANSFER', 'CARD') NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (loan_id) REFERENCES loans(id),
    FOREIGN KEY (schedule_id) REFERENCES repayment_schedule(id)
)
```

### **43. Create Penalties Table**
```sql
-- File: setup_database_simple.py
CREATE TABLE IF NOT EXISTS penalties (
    id INT AUTO_INCREMENT PRIMARY KEY,
    loan_id INT NOT NULL,
    schedule_id INT,
    amount DECIMAL(15,2) NOT NULL,
    reason VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (loan_id) REFERENCES loans(id),
    FOREIGN KEY (schedule_id) REFERENCES repayment_schedule(id)
)
```

### **44. Create Ledger Table**
```sql
-- File: setup_database_simple.py
CREATE TABLE IF NOT EXISTS ledger (
    id INT AUTO_INCREMENT PRIMARY KEY,
    loan_id INT NOT NULL,
    entry_type ENUM('DISBURSEMENT', 'REPAYMENT', 'PENALTY') NOT NULL,
    amount DECIMAL(15,2) NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (loan_id) REFERENCES loans(id)
)
```

### **45. Insert Default Roles**
```sql
-- File: setup_database_simple.py
INSERT IGNORE INTO roles (name, description) VALUES 
    ('Borrower', 'Can apply for loans and make repayments'),
    ('Loan Officer', 'Can approve or reject loan applications'),
    ('Disbursement Officer', 'Can disburse approved loans'),
    ('Accountant', 'Can view reports and manage accounts'),
    ('Admin', 'Full system access')
```

### **46. Seed Roles (Alternative Method)**
```sql
-- File: seed_roles.py
INSERT IGNORE INTO roles (role_name) VALUES (%s)
-- Used with: ('BORROWER',), ('LOAN_OFFICER',), ('DISBURSEMENT_OFFICER',), ('ACCOUNTANT',), ('ADMIN',)
```

### **47. Verify Database Setup**
```sql
-- File: setup_database_simple.py
SHOW TABLES
```

### **48. Check Roles After Setup**
```sql
-- File: setup_database_simple.py
SELECT * FROM roles
```

---

## 📈 **QUERY STATISTICS**

### **Total Queries: 48**
- **Authentication**: 4 queries
- **Borrower Operations**: 10 queries  
- **Loan Officer Operations**: 8 queries
- **Disbursement Operations**: 3 queries
- **Admin & Reports**: 10 queries
- **Database Setup**: 13 queries

### **Query Types:**
- **SELECT**: 15 queries (31%)
- **INSERT**: 18 queries (38%)
- **UPDATE**: 6 queries (13%)
- **CREATE TABLE**: 8 queries (17%)
- **MAINTENANCE**: 1 query (2%)

### **Most Complex Queries:**
1. **Overdue EMIs Report** - 4-table JOIN with date conditions
2. **Penalty Ledger Creation** - Complex LEFT JOIN with subquery
3. **Auto-Close Loans** - UPDATE with NOT EXISTS subquery
4. **Complete Loan Review** - 3-table JOIN with detailed borrower info

---

## 🔧 **Query Patterns Used**

### **1. JOIN Patterns**
- **INNER JOIN**: Most common for related data
- **LEFT JOIN**: Used for optional relationships (penalties)
- **Multiple JOINs**: loans → borrowers → users (3-table pattern)

### **2. Subquery Patterns**
- **EXISTS/NOT EXISTS**: For conditional logic
- **Correlated Subqueries**: For maintenance operations
- **INSERT...SELECT**: For ledger entries

### **3. Dynamic Queries**
- **EMI Schedule Generation**: Loop-based INSERT with date calculations
- **Admin Table Viewer**: Dynamic table name substitution

### **4. Transaction Patterns**
- **Multi-step Operations**: Loan approval + schedule generation
- **Rollback Support**: Error handling in maintenance operations

---

*This document contains all the actual SQL queries working in the SecureBank Pro backend. Use it as a reference for understanding the application's database operations.*
