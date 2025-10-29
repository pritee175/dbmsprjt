# 🚀 HOW TO RUN THE LOAN MANAGEMENT SYSTEM

Follow these steps in order to get your project running properly.

---

## 📋 STEP 1: Setup MySQL Database

### In MySQL Workbench:

1. **Open MySQL Workbench**
2. **Connect to your MySQL Server** (localhost)
3. **Open the setup script:**
   - Click `File` → `Open SQL Script`
   - Navigate to: `c:\Users\Dell\Desktop\DBMS_Project\sql\COMPLETE_SETUP.sql`
4. **Execute the script:**
   - Click the lightning bolt icon ⚡ (Execute)
   - Wait for completion
5. **Verify success:**
   - You should see "✅ DATABASE SETUP COMPLETE!"
   - Check that 5 roles are created
   - All 8 tables should be listed

**✅ Database is now ready!**

---

## 📋 STEP 2: Install Python Dependencies

### In PowerShell/Command Prompt:

```powershell
# Navigate to project directory
cd c:\Users\Dell\Desktop\DBMS_Project

# Install dependencies
pip install -r requirements.txt
```

**Required packages:**
- Flask (web framework)
- mysql-connector-python (database connector)
- Werkzeug (password hashing)

---

## 📋 STEP 3: Configure Database Connection

Check the file `config.py` and ensure these settings match your MySQL:

```python
'host': 'localhost'
'user': 'root'
'password': 'root@123'  # ⚠️ Change this to YOUR MySQL password
'database': 'loan_management'
```

**⚠️ IMPORTANT:** Update the password in `config.py` if your MySQL password is different!

---

## 📋 STEP 4: Run the Flask Application

### In PowerShell/Command Prompt:

```powershell
# Make sure you're in the project directory
cd c:\Users\Dell\Desktop\DBMS_Project

# Run the application
python app.py
```

**You should see:**
```
 * Running on http://127.0.0.1:5000
 * Debug mode: on
```

---

## 📋 STEP 5: Access the Application

1. **Open your web browser**
2. **Go to:** `http://127.0.0.1:5000` or `http://localhost:5000`
3. **You should see the login page**

---

## 👥 STEP 6: Create Your First User

### Register as a Borrower:

1. Click **"Register"** or go to `http://localhost:5000/auth/register`
2. Fill in the form:
   - **Full Name:** Your name
   - **Email:** your.email@example.com
   - **Phone Number:** 1234567890 (10 digits)
   - **Password:** your_password
3. Click **"Register"**
4. You'll be redirected to login

### Login:

1. Enter your email and password
2. Click **"Login"**
3. You'll see the Borrower Dashboard

---

## 🎯 STEP 7: Test the Application

### As a Borrower:

1. **Apply for a loan:**
   - Click "Apply" in the navigation
   - Fill in loan details:
     - Amount: 100000
     - Term (months): 12
     - Interest Rate: 10.5
     - Interest Type: SIMPLE or COMPOUND
   - Click "Submit"
   - ✅ You should see "Loan application submitted" (NO MORE ERROR!)

2. **View your loans:**
   - Click "My Loans"
   - You should see your loan with status "APPLIED"

---

## 👨‍💼 STEP 8: Create Admin User (Optional)

To view all tables and manage the system, create an admin user:

### In MySQL Workbench, run:

```sql
USE loan_management;

-- Create admin user
INSERT INTO users (name, email, password_hash, role_id) 
VALUES ('Admin User', 'admin@loan.com', 
        'scrypt:32768:8:1$YourHashHere', 5);

-- Note: For proper password, register normally then update role in MySQL:
-- UPDATE users SET role_id = 5 WHERE email = 'your@email.com';
```

**OR** easier method:

1. Register normally as a borrower with email `admin@loan.com`
2. Then in MySQL Workbench run:
```sql
USE loan_management;
UPDATE users SET role_id = 5 WHERE email = 'admin@loan.com';
```
3. Logout and login again as admin
4. You'll see "View Tables" in navigation

---

## 🔍 STEP 9: View Database Tables

### Method 1: In the Web App (as Admin)

1. Login as ADMIN or ACCOUNTANT
2. Click **"View Tables"** in navigation
3. Click on any table name to view data

### Method 2: In MySQL Workbench

Run this script:
```
c:\Users\Dell\Desktop\DBMS_Project\sql\view_all_tables.sql
```

---

## ✅ VERIFICATION CHECKLIST

- [ ] MySQL database `loan_management` exists
- [ ] All 8 tables created (roles, users, borrowers, loans, etc.)
- [ ] 5 roles inserted
- [ ] Flask app runs without errors
- [ ] Can access http://localhost:5000
- [ ] Can register a new user
- [ ] Can login successfully
- [ ] Can apply for a loan (NO "Borrower profile not found" error)
- [ ] Loan appears in "My Loans" with status "APPLIED"

---

## 🐛 TROUBLESHOOTING

### Error: "Access denied for user 'root'@'localhost'"
**Solution:** Update password in `config.py` line 13

### Error: "Unknown database 'loan_management'"
**Solution:** Run `sql\COMPLETE_SETUP.sql` in MySQL Workbench

### Error: "No module named 'flask'"
**Solution:** Run `pip install -r requirements.txt`

### Error: "Borrower profile not found"
**Solution:** Run `sql\fix_borrower_profiles.sql` in MySQL Workbench

### Port 5000 already in use
**Solution:** 
- Stop other Flask apps
- Or change port in `app.py`: `app.run(debug=True, port=5001)`

---

## 📊 USEFUL SQL QUERIES FOR MYSQL WORKBENCH

### View all users:
```sql
USE loan_management;
SELECT * FROM users;
```

### View all borrowers with names:
```sql
USE loan_management;
SELECT b.borrower_id, u.name, u.email, b.phone 
FROM borrowers b 
JOIN users u ON b.user_id = u.user_id;
```

### View all loans with borrower names:
```sql
USE loan_management;
SELECT l.loan_id, u.name, l.principal, l.interest_rate, l.status 
FROM loans l 
JOIN borrowers b ON l.borrower_id = b.borrower_id 
JOIN users u ON b.user_id = u.user_id;
```

### Check for users without borrower profiles:
```sql
USE loan_management;
SELECT u.user_id, u.name, u.email
FROM users u
JOIN roles r ON u.role_id = r.role_id
LEFT JOIN borrowers b ON u.user_id = b.user_id
WHERE r.role_name = 'BORROWER' AND b.borrower_id IS NULL;
```

---

## 🎉 SUCCESS!

If you've completed all steps, your Loan Management System is now running properly!

**Next steps:**
- Create loan officer users to approve loans
- Create disbursement officer users to disburse loans
- Explore the admin reports
- Test the complete loan lifecycle

---

## 📞 QUICK REFERENCE

- **Web App:** http://localhost:5000
- **Database:** loan_management
- **MySQL User:** root
- **Project Path:** c:\Users\Dell\Desktop\DBMS_Project

**Main SQL Scripts:**
- `sql\COMPLETE_SETUP.sql` - Initial database setup
- `sql\view_all_tables.sql` - View all data
- `sql\fix_borrower_profiles.sql` - Fix existing users
- `sql\quick_view_tables.sql` - Quick table queries
