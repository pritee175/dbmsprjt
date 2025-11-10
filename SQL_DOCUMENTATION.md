# 🗄️ SQL Documentation - SecureBank Pro
## Complete Database Guide

---

## 📋 **TABLE OF CONTENTS**
1. [Database Overview](#database-overview)
2. [Table Structures](#table-structures)
3. [Relationships & Foreign Keys](#relationships--foreign-keys)
4. [SQL Scripts](#sql-scripts)
5. [Sample Queries](#sample-queries)
6. [Stored Procedures](#stored-procedures)
7. [Indexes & Performance](#indexes--performance)
8. [Data Types & Constraints](#data-types--constraints)

---

## 🎯 **DATABASE OVERVIEW**

### **Database Name**: `loan_management`
### **Database Engine**: MySQL 8.0+
### **Character Set**: utf8mb4
### **Collation**: utf8mb4_unicode_ci

### **Core Tables (7 Tables + 1 Conceptual)**
1. **roles** - User role definitions
2. **users** - System users
3. **borrowers** - Customer profiles
4. **loans** - Loan applications
5. **penalties** - Late payment penalties
6. **ledger** - Financial transaction log
7. **loan_documents** - Document uploads (created dynamically)
8. **payments** - Payment records (not in actual project - included for learning cycle completion)

---

## 🏗️ **TABLE STRUCTURES**

### **1. ROLES Table**
```sql
CREATE TABLE IF NOT EXISTS roles (
    role_id INT AUTO_INCREMENT PRIMARY KEY,
    role_name ENUM('BORROWER', 'LOAN_OFFICER', 'DISBURSEMENT_OFFICER', 'ACCOUNTANT', 'ADMIN') NOT NULL UNIQUE
);

-- Default Roles Data
INSERT IGNORE INTO roles (role_id, role_name) VALUES 
(1, 'BORROWER'),
(2, 'LOAN_OFFICER'),
(3, 'DISBURSEMENT_OFFICER'),
(4, 'ACCOUNTANT'),
(5, 'ADMIN');
```

### **2. USERS Table**
```sql
CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role_id INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (role_id) REFERENCES roles(role_id)
);
```

### **3. BORROWERS Table**
```sql
CREATE TABLE IF NOT EXISTS borrowers (
    borrower_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT UNIQUE,
    dob DATE,
    phone VARCHAR(15) UNIQUE NOT NULL,
    address TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);
```

### **4. LOANS Table**
```sql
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
```

### **5. PENALTIES Table**
```sql
CREATE TABLE IF NOT EXISTS penalties (
    penalty_id INT AUTO_INCREMENT PRIMARY KEY,
    loan_id INT,
    penalty_amount DECIMAL(12,2) NOT NULL,
    applied_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    reason VARCHAR(255),
    FOREIGN KEY (loan_id) REFERENCES loans(loan_id)
);
```

### **6. LEDGER Table**
```sql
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
```

### **7. LOAN_DOCUMENTS Table (Created Dynamically)**
```sql
CREATE TABLE IF NOT EXISTS loan_documents (
    document_id INT AUTO_INCREMENT PRIMARY KEY,
    loan_id INT NOT NULL,
    file_name VARCHAR(255) NOT NULL,
    file_path VARCHAR(255) NOT NULL,
    content_type VARCHAR(100),
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (loan_id) REFERENCES loans(loan_id)
);
```

### **8. PAYMENTS Table (NOT IN ACTUAL PROJECT - For Learning Cycle Completion)**
```sql
-- ⚠️ NOTE: This table does NOT exist in the actual project
-- It's included here for educational purposes to show complete loan cycle
CREATE TABLE IF NOT EXISTS payments (
    payment_id INT AUTO_INCREMENT PRIMARY KEY,
    loan_id INT NOT NULL,
    payment_amount DECIMAL(10,2) NOT NULL,
    payment_date DATE NOT NULL,
    payment_method VARCHAR(50) DEFAULT 'ONLINE',
    transaction_id VARCHAR(100),
    principal_amount DECIMAL(10,2),
    interest_amount DECIMAL(10,2),
    payment_status ENUM('PENDING', 'COMPLETED', 'FAILED') DEFAULT 'COMPLETED',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (loan_id) REFERENCES loans(loan_id)
);
```

---

## 🔗 **ENTITY RELATIONSHIP DIAGRAM (ERD)**

### **📊 Complete ER Diagram Structure**

```
                    ┌─────────────┐
                    │    ROLES    │
                    │─────────────│
                    │ role_id (PK)│
                    │ role_name   │
                    └─────────────┘
                           │
                           │ 1:M
                           ▼
                    ┌─────────────┐
                    │    USERS    │
                    │─────────────│
                    │ user_id (PK)│
                    │ name        │
                    │ email       │
                    │ password_hash│
                    │ role_id (FK)│
                    │ created_at  │
                    └─────────────┘
                           │
                           │ 1:1
                           ▼
                    ┌─────────────┐
                    │  BORROWERS  │
                    │─────────────│
                    │borrower_id(PK)│
                    │ user_id (FK)│
                    │ dob         │
                    │ phone       │
                    │ address     │
                    │ created_at  │
                    └─────────────┘
                           │
                           │ 1:M
                           ▼
                    ┌─────────────┐
                    │    LOANS    │
                    │─────────────│
                    │ loan_id (PK)│
                    │borrower_id(FK)│
                    │ principal   │
                    │interest_rate│
                    │ term_months │
                    │ loan_type   │
                    │ status      │
                    │disbursement_date│
                    │ created_at  │
                    └─────────────┘
                           │
              ┌────────────┼────────────┬────────────┐
              │            │            │            │
              ▼            ▼            ▼            ▼
    ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐
    │ PENALTIES   │ │   LEDGER    │ │LOAN_        │ │  PAYMENTS   │
    │─────────────│ │─────────────│ │DOCUMENTS    │ │─────────────│
    │penalty_id(PK)│ │ledger_id(PK)│ │─────────────│ │payment_id   │
    │loan_id (FK) │ │ loan_id (FK)│ │document_id  │ │   (PK)      │
    │penalty_amount│ │borrower_id  │ │   (PK)      │ │loan_id (FK) │
    │applied_date │ │   (FK)      │ │loan_id (FK) │ │payment_amount│
    │ reason      │ │ entry_type  │ │ file_name   │ │payment_date │
    │             │ │ amount      │ │ file_path   │ │payment_method│
    │             │ │ entry_date  │ │content_type │ │transaction_id│
    │             │ │ remarks     │ │uploaded_at  │ │principal_amount│
    │             │ │             │ │             │ │interest_amount│
    │             │ │             │ │             │ │payment_status│
    │             │ │             │ │             │ │ created_at  │
    │             │ │             │ │             │ │             │
    │             │ │             │ │             │ │⚠️ NOT IN    │
    │             │ │             │ │             │ │ PROJECT     │
    └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘
```

### **🔍 ER Diagram Explanation**

#### **1. Entity Types**
- **Strong Entities**: ROLES, USERS, LOANS (have their own primary keys)
- **Weak Entities**: BORROWERS (depends on USERS)
- **Conceptual Entity**: PAYMENTS (not in actual project - for learning purposes)

#### **2. Relationship Types**

##### **One-to-Many (1:M) Relationships**
```sql
-- ROLES → USERS (One role can have many users)
ROLES.role_id ←→ USERS.role_id

-- BORROWERS → LOANS (One borrower can have many loans)
BORROWERS.borrower_id ←→ LOANS.borrower_id

-- LOANS → PENALTIES (One loan can have many penalties)
LOANS.loan_id ←→ PENALTIES.loan_id

-- LOANS → LEDGER (One loan can have many ledger entries)
LOANS.loan_id ←→ LEDGER.loan_id

-- BORROWERS → LEDGER (One borrower can have many ledger entries)
BORROWERS.borrower_id ←→ LEDGER.borrower_id

-- LOANS → LOAN_DOCUMENTS (One loan can have many documents)
LOANS.loan_id ←→ LOAN_DOCUMENTS.loan_id

-- LOANS → PAYMENTS (One loan can have many payments) [CONCEPTUAL ONLY]
LOANS.loan_id ←→ PAYMENTS.loan_id
```

##### **One-to-One (1:1) Relationships**
```sql
-- USERS → BORROWERS (One user can be one borrower)
USERS.user_id ←→ BORROWERS.user_id
```

#### **3. Cardinality Constraints**

| Relationship | Entity 1 | Cardinality | Entity 2 | Description |
|--------------|----------|-------------|----------|-------------|
| Role Assignment | ROLES | 1:M | USERS | Each role can be assigned to many users |
| User Profile | USERS | 1:1 | BORROWERS | Each user can have one borrower profile |
| Loan Ownership | BORROWERS | 1:M | LOANS | Each borrower can have multiple loans |
| Penalty Records | LOANS | 1:M | PENALTIES | Each loan can have multiple penalties |
| Financial Ledger | LOANS | 1:M | LEDGER | Each loan has multiple ledger entries |
| Borrower Ledger | BORROWERS | 1:M | LEDGER | Each borrower has multiple ledger entries |
| Document Upload | LOANS | 1:M | LOAN_DOCUMENTS | Each loan can have multiple documents |
| Payment History | LOANS | 1:M | PAYMENTS | Each loan can have multiple payments (CONCEPTUAL) |

#### **4. Participation Constraints**

##### **Total Participation (Mandatory)**
- Every USER must have a ROLE
- Every BORROWER must be linked to a USER
- Every LOAN must belong to a BORROWER
- Every LOAN_DOCUMENT must be linked to a LOAN
- Every PAYMENT must be linked to a LOAN

##### **Partial Participation (Optional)**
- Not every USER needs to be a BORROWER
- Not every LOAN needs to have DOCUMENTS
- Not every LOAN needs to have REVIEWS
- Not every LOAN needs to have PAYMENTS yet

### **🗝️ Primary and Foreign Key Relationships**

#### **Primary Keys (PK)**
```sql
ROLES: role_id
USERS: user_id
BORROWERS: borrower_id
LOANS: loan_id
PENALTIES: penalty_id
LEDGER: ledger_id
LOAN_DOCUMENTS: document_id
PAYMENTS: payment_id (CONCEPTUAL ONLY)
```

#### **Foreign Key Constraints**
```sql
-- USERS table
USERS.role_id REFERENCES ROLES(role_id)

-- BORROWERS table
BORROWERS.user_id REFERENCES USERS(user_id)

-- LOANS table
LOANS.borrower_id REFERENCES BORROWERS(borrower_id)

-- PENALTIES table
PENALTIES.loan_id REFERENCES LOANS(loan_id)

-- LEDGER table
LEDGER.loan_id REFERENCES LOANS(loan_id)
LEDGER.borrower_id REFERENCES BORROWERS(borrower_id)

-- LOAN_DOCUMENTS table
LOAN_DOCUMENTS.loan_id REFERENCES LOANS(loan_id)

-- PAYMENTS table (CONCEPTUAL ONLY - NOT IN ACTUAL PROJECT)
PAYMENTS.loan_id REFERENCES LOANS(loan_id)
```

### **📋 Business Rules Reflected in ERD**

1. **User Management**: Every user has exactly one role (BORROWER, LOAN_OFFICER, etc.)
2. **Borrower Profile**: Only users with BORROWER role can have borrower profiles
3. **Loan Application**: Only borrowers can apply for loans
4. **Penalty System**: Late payments incur penalties
5. **Financial Ledger**: All financial transactions are recorded in the ledger
6. **Document Management**: Each document belongs to exactly one loan
7. **Payment System**: Conceptual payment tracking (not implemented in actual project)
8. **Audit Trail**: All entities have timestamp fields for tracking

### **🔄 Data Flow in the System**

```
1. USER Registration → USERS table
2. Role Assignment → Link to ROLES table
3. Borrower Profile → BORROWERS table (if role = BORROWER)
4. Loan Application → LOANS table
5. Document Upload → LOAN_DOCUMENTS table
6. Loan Approval → Update LOANS.status
7. Disbursement → LEDGER entry (DISBURSEMENT)
8. Payment Processing → PAYMENTS table (CONCEPTUAL ONLY)
9. Late Payment → PENALTIES table
10. Financial Tracking → LEDGER table (all transactions)
```

---

## 📜 **SQL SCRIPTS**

### **Complete Database Setup Script**
```sql
-- COMPLETE_SETUP.sql
DROP DATABASE IF EXISTS loan_management;
CREATE DATABASE loan_management CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE loan_management;

-- Create all tables (as shown above)
-- Insert sample data
-- Create indexes
-- Set up stored procedures
```

### **Sample Data Insertion**
```sql
-- Insert Demo Users
INSERT INTO users (full_name, email, password_hash, role_id, phone) VALUES
('Rajesh Kumar', 'rajesh@demo.com', '$2b$12$hash...', 1, '9876543210'),
('Priya Sharma', 'priya@demo.com', '$2b$12$hash...', 1, '9876543211'),
('Vikram Singh', 'officer@demo.com', '$2b$12$hash...', 2, '9876543212'),
('Anjali Mehta', 'disburse@demo.com', '$2b$12$hash...', 3, '9876543213'),
('Admin User', 'admin@demo.com', '$2b$12$hash...', 4, '9876543214');

-- Insert Borrower Profiles
INSERT INTO borrowers (user_id, phone, address, income, employment_status) VALUES
(1, '9876543210', 'Mumbai, Maharashtra', 50000.00, 'EMPLOYED'),
(2, '9876543211', 'Delhi, India', 75000.00, 'EMPLOYED');

-- Insert Sample Loans
INSERT INTO loans (borrower_id, principal, interest_rate, term_months, status) VALUES
(1, 100000.00, 8.5, 24, 'APPLIED'),
(1, 50000.00, 9.0, 12, 'REJECTED'),
(2, 200000.00, 7.5, 36, 'APPROVED');
```

---

## 🔍 **COMPREHENSIVE SQL QUERIES**

### **📚 JOIN OPERATIONS - Complete Learning Guide**

#### **1. INNER JOIN - Get matching records from both tables**
```sql
-- Basic INNER JOIN: Get borrowers with their user details
SELECT 
    u.user_id,
    u.full_name,
    u.email,
    b.phone,
    b.income,
    b.employment_status
FROM users u
INNER JOIN borrowers b ON u.user_id = b.user_id;

-- Multiple INNER JOINs: Get loan details with borrower and user info
SELECT 
    l.loan_id,
    u.full_name AS borrower_name,
    u.email,
    b.phone,
    l.principal,
    l.interest_rate,
    l.term_months,
    l.status,
    l.application_date
FROM loans l
INNER JOIN borrowers b ON l.borrower_id = b.borrower_id
INNER JOIN users u ON b.user_id = u.user_id
ORDER BY l.application_date DESC;
```

#### **2. LEFT JOIN - Get all records from left table, matching from right**
```sql
-- Get all users and their borrower profiles (if they exist)
SELECT 
    u.user_id,
    u.full_name,
    u.email,
    r.role_name,
    b.phone,
    b.income,
    CASE 
        WHEN b.borrower_id IS NULL THEN 'Not a Borrower'
        ELSE 'Borrower'
    END AS borrower_status
FROM users u
LEFT JOIN borrowers b ON u.user_id = b.user_id
LEFT JOIN roles r ON u.role_id = r.role_id
ORDER BY u.full_name;

-- Get all borrowers and their loans (including those without loans)
SELECT 
    u.full_name,
    b.borrower_id,
    COUNT(l.loan_id) as total_loans,
    COALESCE(SUM(l.principal), 0) as total_loan_amount
FROM users u
INNER JOIN borrowers b ON u.user_id = b.user_id
LEFT JOIN loans l ON b.borrower_id = l.borrower_id
GROUP BY u.full_name, b.borrower_id;
```

#### **3. RIGHT JOIN - Get all records from right table, matching from left**
```sql
-- Get all loans and their reviews (including loans without reviews)
SELECT 
    l.loan_id,
    l.principal,
    l.status,
    lr.review_status,
    lr.review_comments,
    u.full_name as reviewer_name
FROM loan_reviews lr
RIGHT JOIN loans l ON lr.loan_id = l.loan_id
LEFT JOIN users u ON lr.reviewer_id = u.user_id
ORDER BY l.loan_id;
```

#### **4. FULL OUTER JOIN (Using UNION)**
```sql
-- MySQL doesn't support FULL OUTER JOIN, so we use UNION
-- Get all users and all borrowers (complete picture)
SELECT 
    u.user_id,
    u.full_name,
    u.email,
    b.borrower_id,
    'User' as source_table
FROM users u
LEFT JOIN borrowers b ON u.user_id = b.user_id

UNION

SELECT 
    u.user_id,
    u.full_name,
    u.email,
    b.borrower_id,
    'Borrower' as source_table
FROM borrowers b
RIGHT JOIN users u ON b.user_id = u.user_id
WHERE u.user_id IS NULL;
```

#### **5. SELF JOIN - Join table with itself**
```sql
-- Find users who registered on the same day
SELECT 
    u1.full_name as user1,
    u2.full_name as user2,
    DATE(u1.created_at) as registration_date
FROM users u1
INNER JOIN users u2 ON DATE(u1.created_at) = DATE(u2.created_at)
WHERE u1.user_id < u2.user_id
ORDER BY registration_date;
```

#### **6. CROSS JOIN - Cartesian product**
```sql
-- Get all possible combinations of loan types and employment statuses
SELECT 
    DISTINCT l.loan_type,
    b.employment_status,
    COUNT(*) as combination_count
FROM loans l
CROSS JOIN borrowers b
GROUP BY l.loan_type, b.employment_status;
```

### **🔍 ADVANCED JOIN QUERIES**

#### **7. Complex Multi-Table JOINs**
```sql
-- Complete loan application details with all related information
SELECT 
    l.loan_id,
    u.full_name AS borrower_name,
    u.email,
    b.phone,
    b.income,
    b.employment_status,
    l.principal,
    l.interest_rate,
    l.term_months,
    l.status,
    l.application_date,
    lr.review_status,
    lr.review_comments,
    reviewer.full_name AS reviewed_by,
    d.disbursement_amount,
    d.disbursement_date,
    COUNT(ld.document_id) as total_documents,
    COUNT(p.payment_id) as total_payments
FROM loans l
INNER JOIN borrowers b ON l.borrower_id = b.borrower_id
INNER JOIN users u ON b.user_id = u.user_id
LEFT JOIN loan_reviews lr ON l.loan_id = lr.loan_id
LEFT JOIN users reviewer ON lr.reviewer_id = reviewer.user_id
LEFT JOIN disbursements d ON l.loan_id = d.loan_id
LEFT JOIN loan_documents ld ON l.loan_id = ld.loan_id
LEFT JOIN payments p ON l.loan_id = p.loan_id
GROUP BY l.loan_id, u.full_name, u.email, b.phone, b.income, 
         b.employment_status, l.principal, l.interest_rate, 
         l.term_months, l.status, l.application_date,
         lr.review_status, lr.review_comments, reviewer.full_name,
         d.disbursement_amount, d.disbursement_date
ORDER BY l.application_date DESC;
```

#### **8. Conditional JOINs with CASE statements**
```sql
-- Loan performance analysis with conditional logic
SELECT 
    l.loan_id,
    u.full_name,
    l.principal,
    l.status,
    CASE 
        WHEN l.status = 'ACTIVE' AND p.payment_count >= l.term_months THEN 'Fully Paid'
        WHEN l.status = 'ACTIVE' AND p.payment_count > 0 THEN 'Partially Paid'
        WHEN l.status = 'ACTIVE' AND p.payment_count = 0 THEN 'No Payments'
        ELSE l.status
    END AS payment_status,
    COALESCE(p.payment_count, 0) as payments_made,
    COALESCE(p.total_paid, 0) as amount_paid,
    (l.principal - COALESCE(p.total_paid, 0)) as outstanding_balance
FROM loans l
INNER JOIN borrowers b ON l.borrower_id = b.borrower_id
INNER JOIN users u ON b.user_id = u.user_id
LEFT JOIN (
    SELECT 
        loan_id,
        COUNT(*) as payment_count,
        SUM(payment_amount) as total_paid
    FROM payments 
    WHERE payment_status = 'COMPLETED'
    GROUP BY loan_id
) p ON l.loan_id = p.loan_id
ORDER BY l.loan_id;
```

### **📊 SUBQUERIES AND NESTED QUERIES**

#### **9. Subqueries in WHERE clause**
```sql
-- Find borrowers who have loans above average loan amount
SELECT 
    u.full_name,
    b.income,
    l.principal,
    l.status
FROM users u
INNER JOIN borrowers b ON u.user_id = b.user_id
INNER JOIN loans l ON b.borrower_id = l.borrower_id
WHERE l.principal > (
    SELECT AVG(principal) 
    FROM loans 
    WHERE status NOT IN ('REJECTED')
)
ORDER BY l.principal DESC;

-- Find users who have never applied for loans
SELECT 
    u.full_name,
    u.email,
    r.role_name
FROM users u
INNER JOIN roles r ON u.role_id = r.role_id
WHERE u.user_id NOT IN (
    SELECT DISTINCT b.user_id 
    FROM borrowers b
    INNER JOIN loans l ON b.borrower_id = l.borrower_id
)
AND r.role_name = 'BORROWER';
```

#### **10. Correlated Subqueries**
```sql
-- Find each borrower's highest loan amount
SELECT 
    u.full_name,
    l.loan_id,
    l.principal,
    l.status
FROM users u
INNER JOIN borrowers b ON u.user_id = b.user_id
INNER JOIN loans l ON b.borrower_id = l.borrower_id
WHERE l.principal = (
    SELECT MAX(l2.principal)
    FROM loans l2
    WHERE l2.borrower_id = l.borrower_id
)
ORDER BY l.principal DESC;
```

#### **11. EXISTS and NOT EXISTS**
```sql
-- Find borrowers who have at least one approved loan
SELECT 
    u.full_name,
    b.income,
    b.employment_status
FROM users u
INNER JOIN borrowers b ON u.user_id = b.user_id
WHERE EXISTS (
    SELECT 1 
    FROM loans l 
    WHERE l.borrower_id = b.borrower_id 
    AND l.status = 'APPROVED'
);

-- Find borrowers who have never had a rejected loan
SELECT 
    u.full_name,
    COUNT(l.loan_id) as total_loans
FROM users u
INNER JOIN borrowers b ON u.user_id = b.user_id
LEFT JOIN loans l ON b.borrower_id = l.borrower_id
WHERE NOT EXISTS (
    SELECT 1 
    FROM loans l2 
    WHERE l2.borrower_id = b.borrower_id 
    AND l2.status = 'REJECTED'
)
GROUP BY u.full_name, u.user_id
HAVING COUNT(l.loan_id) > 0;
```

### **Advanced Queries**

#### **4. Loan Portfolio Summary by Borrower**
```sql
SELECT 
    u.full_name,
    COUNT(l.loan_id) as total_loans,
    SUM(CASE WHEN l.status = 'ACTIVE' THEN l.principal ELSE 0 END) as active_amount,
    SUM(CASE WHEN l.status = 'CLOSED' THEN l.principal ELSE 0 END) as closed_amount,
    AVG(l.interest_rate) as avg_interest_rate
FROM users u
JOIN borrowers b ON u.user_id = b.user_id
LEFT JOIN loans l ON b.borrower_id = l.borrower_id
GROUP BY u.user_id, u.full_name;
```

#### **5. Monthly Disbursement Report**
```sql
SELECT 
    DATE_FORMAT(d.disbursement_date, '%Y-%m') as month,
    COUNT(d.disbursement_id) as total_disbursements,
    SUM(d.disbursement_amount) as total_amount,
    AVG(d.disbursement_amount) as avg_amount
FROM disbursements d
WHERE d.status = 'COMPLETED'
GROUP BY DATE_FORMAT(d.disbursement_date, '%Y-%m')
ORDER BY month DESC;
```

#### **6. Loan Performance Analytics**
```sql
SELECT 
    l.status,
    COUNT(*) as loan_count,
    SUM(l.principal) as total_principal,
    AVG(l.interest_rate) as avg_interest_rate,
    AVG(l.term_months) as avg_term_months
FROM loans l
GROUP BY l.status
ORDER BY loan_count DESC;
```

---

## ⚙️ **STORED PROCEDURES**

### **1. Calculate EMI Procedure**
```sql
DELIMITER //
CREATE PROCEDURE CalculateEMI(
    IN p_principal DECIMAL(12,2),
    IN p_rate DECIMAL(5,2),
    IN p_months INT,
    OUT p_emi DECIMAL(10,2)
)
BEGIN
    DECLARE monthly_rate DECIMAL(10,8);
    SET monthly_rate = p_rate / (12 * 100);
    
    IF monthly_rate = 0 THEN
        SET p_emi = p_principal / p_months;
    ELSE
        SET p_emi = p_principal * monthly_rate * 
                   POWER(1 + monthly_rate, p_months) / 
                   (POWER(1 + monthly_rate, p_months) - 1);
    END IF;
END //
DELIMITER ;
```

### **2. Update Loan Status Procedure**
```sql
DELIMITER //
CREATE PROCEDURE UpdateLoanStatus(
    IN p_loan_id INT,
    IN p_new_status VARCHAR(20),
    IN p_user_id INT
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;
    
    START TRANSACTION;
    
    UPDATE loans 
    SET status = p_new_status,
        approval_date = CASE WHEN p_new_status = 'APPROVED' THEN NOW() ELSE approval_date END
    WHERE loan_id = p_loan_id;
    
    INSERT INTO loan_reviews (loan_id, reviewer_id, review_status, reviewed_at)
    VALUES (p_loan_id, p_user_id, p_new_status, NOW());
    
    COMMIT;
END //
DELIMITER ;
```

### **3. Generate Payment Schedule**
```sql
DELIMITER //
CREATE PROCEDURE GeneratePaymentSchedule(
    IN p_loan_id INT
)
BEGIN
    DECLARE v_principal DECIMAL(12,2);
    DECLARE v_rate DECIMAL(5,2);
    DECLARE v_months INT;
    DECLARE v_emi DECIMAL(10,2);
    DECLARE v_start_date DATE;
    DECLARE v_counter INT DEFAULT 1;
    
    SELECT principal, interest_rate, term_months, CURDATE()
    INTO v_principal, v_rate, v_months, v_start_date
    FROM loans WHERE loan_id = p_loan_id;
    
    CALL CalculateEMI(v_principal, v_rate, v_months, v_emi);
    
    CREATE TEMPORARY TABLE temp_schedule (
        payment_number INT,
        due_date DATE,
        emi_amount DECIMAL(10,2),
        principal_amount DECIMAL(10,2),
        interest_amount DECIMAL(10,2),
        balance DECIMAL(12,2)
    );
    
    WHILE v_counter <= v_months DO
        -- Insert payment schedule logic here
        SET v_counter = v_counter + 1;
    END WHILE;
    
    SELECT * FROM temp_schedule;
    DROP TEMPORARY TABLE temp_schedule;
END //
DELIMITER ;
```

---

## 📊 **INDEXES & PERFORMANCE**

### **Primary Indexes**
```sql
-- Automatically created with PRIMARY KEY constraints
-- Each table has a primary key index

-- Additional Performance Indexes
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role_id);
CREATE INDEX idx_borrowers_user ON borrowers(user_id);
CREATE INDEX idx_loans_borrower ON loans(borrower_id);
CREATE INDEX idx_loans_status ON loans(status);
CREATE INDEX idx_loans_date ON loans(application_date);
CREATE INDEX idx_documents_loan ON loan_documents(loan_id);
CREATE INDEX idx_reviews_loan ON loan_reviews(loan_id);
CREATE INDEX idx_disbursements_loan ON disbursements(loan_id);
CREATE INDEX idx_payments_loan ON payments(loan_id);
```

### **Composite Indexes**
```sql
-- For complex queries
CREATE INDEX idx_loans_status_date ON loans(status, application_date);
CREATE INDEX idx_borrower_income ON borrowers(employment_status, income);
CREATE INDEX idx_payment_date_status ON payments(payment_date, payment_status);
```

---

## 🏷️ **DATA TYPES & CONSTRAINTS**

### **Data Type Choices**
- **INT**: Primary keys, foreign keys, counts
- **VARCHAR**: Names, emails, short text
- **TEXT**: Long descriptions, comments
- **DECIMAL**: Money amounts, interest rates
- **TIMESTAMP**: Date and time tracking
- **DATE**: Due dates, birth dates
- **ENUM**: Status fields with limited options
- **BOOLEAN**: Yes/no flags

### **Constraints**
- **PRIMARY KEY**: Unique identifier for each table
- **FOREIGN KEY**: Maintain referential integrity
- **UNIQUE**: Prevent duplicate emails
- **NOT NULL**: Required fields
- **DEFAULT**: Default values for fields
- **CHECK**: Value validation (MySQL 8.0+)

---

## 🔧 **DATABASE MAINTENANCE**

### **Backup Commands**
```bash
# Full database backup
mysqldump -u root -p loan_management > backup.sql

# Table-specific backup
mysqldump -u root -p loan_management loans > loans_backup.sql

# Restore database
mysql -u root -p loan_management < backup.sql
```

### **Performance Monitoring**
```sql
-- Check table sizes
SELECT 
    table_name,
    table_rows,
    data_length,
    index_length
FROM information_schema.tables 
WHERE table_schema = 'loan_management';

-- Show slow queries
SHOW PROCESSLIST;

-- Analyze table performance
ANALYZE TABLE loans;
```

---

## 📈 **OPTIMIZATION TIPS**

1. **Use appropriate indexes** for frequently queried columns
2. **Limit SELECT queries** - don't use SELECT *
3. **Use EXPLAIN** to analyze query performance
4. **Normalize data** to reduce redundancy
5. **Use connection pooling** for better performance
6. **Regular maintenance** - optimize tables periodically
7. **Monitor query performance** and optimize slow queries

---

*This SQL documentation covers all database aspects of SecureBank Pro. Use it as a reference for database operations, maintenance, and optimization.*
