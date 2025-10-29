# MySQL Workbench Guide - Loan Management System

## 🔧 Problem Fixed

**Issue**: "Borrower profile not found. Please contact admin." when applying for a loan.

**Root Cause**: When users registered, only a `users` table entry was created, but no corresponding `borrowers` table entry was created.

**Solution**: Updated the registration process to automatically create borrower profiles.

---

## 📋 How to Use MySQL Workbench

### 1. **View All Tables and Data**

Open MySQL Workbench and run this script:
```
c:\Users\Dell\Desktop\DBMS_Project\sql\view_all_tables.sql
```

**Steps:**
1. Open MySQL Workbench
2. Connect to your database
3. Click `File` → `Open SQL Script`
4. Navigate to `sql\view_all_tables.sql`
5. Click the lightning bolt icon ⚡ to execute
6. View results in the "Result Grid" panel below

This will show you:
- All roles
- All users
- All borrowers
- All loans
- All repayment schedules
- All repayments
- All penalties
- All ledger entries
- Summary statistics
- Any users missing borrower profiles

---

### 2. **Fix Existing Users Without Borrower Profiles**

If you have existing users who registered before the fix, run:
```
c:\Users\Dell\Desktop\DBMS_Project\sql\fix_borrower_profiles.sql
```

**Steps:**
1. Open MySQL Workbench
2. Click `File` → `Open SQL Script`
3. Navigate to `sql\fix_borrower_profiles.sql`
4. Click the lightning bolt icon ⚡ to execute

This will:
- Check which users are missing borrower profiles
- Automatically create profiles for them
- Verify all borrowers now have profiles

---

### 3. **Quick Table Queries**

You can run these queries directly in MySQL Workbench:

#### View all users:
```sql
USE loan_management;
SELECT * FROM users;
```

#### View all borrowers:
```sql
USE loan_management;
SELECT * FROM borrowers;
```

#### View all loans:
```sql
USE loan_management;
SELECT * FROM loans;
```

#### Check users without borrower profiles:
```sql
USE loan_management;
SELECT u.user_id, u.name, u.email
FROM users u
JOIN roles r ON u.role_id = r.role_id
LEFT JOIN borrowers b ON u.user_id = b.user_id
WHERE r.role_name = 'BORROWER' AND b.borrower_id IS NULL;
```

#### View loans with borrower names:
```sql
USE loan_management;
SELECT 
    l.loan_id,
    u.name AS borrower_name,
    l.principal,
    l.interest_rate,
    l.term_months,
    l.status
FROM loans l
JOIN borrowers b ON l.borrower_id = b.borrower_id
JOIN users u ON b.user_id = u.user_id;
```

---

## 🚀 Testing the Fix

### For New Users:
1. Register a new user through the web app
2. The system will now automatically create a borrower profile
3. You can immediately apply for a loan

### For Existing Users:
1. Run `sql\fix_borrower_profiles.sql` in MySQL Workbench
2. Existing users can now apply for loans

---

## 📊 View Tables in Web Application

If you're logged in as an **ADMIN** or **ACCOUNTANT**:

1. Login to the web application
2. Click on **"View Tables"** in the navigation menu
3. Click on any table name to view its data
4. You can see all records in a formatted table

**Available tables:**
- users
- roles
- borrowers
- loans
- repayment_schedule
- repayments
- penalties
- ledger

---

## 🔍 Verify Everything is Working

Run this in MySQL Workbench to verify:

```sql
USE loan_management;

-- Check if all borrower users have profiles
SELECT 
    COUNT(DISTINCT u.user_id) AS total_borrower_users,
    COUNT(DISTINCT b.borrower_id) AS total_borrower_profiles,
    CASE 
        WHEN COUNT(DISTINCT u.user_id) = COUNT(DISTINCT b.borrower_id) 
        THEN '✓ ALL GOOD!' 
        ELSE '❌ MISMATCH - Run fix_borrower_profiles.sql' 
    END AS status
FROM users u
JOIN roles r ON u.role_id = r.role_id
LEFT JOIN borrowers b ON u.user_id = b.user_id
WHERE r.role_name = 'BORROWER';
```

---

## 📝 Notes

- **Phone numbers**: New registrations require a 10-digit phone number
- **Existing users**: Will have default phone numbers (0000000XXX) - they should update these
- **Admin access**: Only ADMIN and ACCOUNTANT roles can view all tables in the web app
- **MySQL Workbench**: You can always view and modify data directly using the scripts provided

---

## ⚠️ Important

After running the fix script, all existing users should be able to apply for loans without the "Borrower profile not found" error.
