"""Create demo data for hackathon presentation"""
from db import get_connection, init_connection_pool, transaction
from config import get_db_config
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP

print("🎯 Creating Demo Data for Hackathon Presentation...\n")

try:
    db_config = get_db_config()
    init_connection_pool(db_config)
    
    with transaction() as cur:
        
        # ============================================
        # STEP 1: Create Users for Each Role
        # ============================================
        print("👥 Creating demo users for all roles...")
        
        password_hash = generate_password_hash('demo123')  # Password: demo123
        
        # Get role IDs
        cur.execute("SELECT role_id, role_name FROM roles")
        roles = {row['role_name']: row['role_id'] for row in cur.fetchall()}
        
        demo_users = []
        
        # 1. BORROWER - 4 borrowers
        borrowers_data = [
            ('Rajesh Kumar', 'rajesh@demo.com', '9876543210'),
            ('Priya Sharma', 'priya@demo.com', '9876543211'),
            ('Amit Patel', 'amit@demo.com', '9876543212'),
            ('Sneha Reddy', 'sneha@demo.com', '9876543213'),
        ]
        
        borrower_ids = []
        for name, email, phone in borrowers_data:
            cur.execute(
                "INSERT INTO users (name, email, password_hash, role_id) VALUES (%s, %s, %s, %s)",
                (name, email, password_hash, roles['BORROWER'])
            )
            user_id = cur.lastrowid
            cur.execute(
                "INSERT INTO borrowers (user_id, phone) VALUES (%s, %s)",
                (user_id, phone)
            )
            borrower_ids.append(cur.lastrowid)
            print(f"   ✅ BORROWER: {name} (Email: {email}, Pass: demo123)")
        
        # 2. LOAN_OFFICER
        cur.execute(
            "INSERT INTO users (name, email, password_hash, role_id) VALUES (%s, %s, %s, %s)",
            ('Vikram Singh', 'officer@demo.com', password_hash, roles['LOAN_OFFICER'])
        )
        officer_id = cur.lastrowid
        print(f"   ✅ LOAN_OFFICER: Vikram Singh (Email: officer@demo.com, Pass: demo123)")
        
        # 3. DISBURSEMENT_OFFICER
        cur.execute(
            "INSERT INTO users (name, email, password_hash, role_id) VALUES (%s, %s, %s, %s)",
            ('Anjali Mehta', 'disburse@demo.com', password_hash, roles['DISBURSEMENT_OFFICER'])
        )
        disburse_id = cur.lastrowid
        print(f"   ✅ DISBURSEMENT_OFFICER: Anjali Mehta (Email: disburse@demo.com, Pass: demo123)")
        
        # 4. ADMIN
        cur.execute(
            "INSERT INTO users (name, email, password_hash, role_id) VALUES (%s, %s, %s, %s)",
            ('Admin User', 'admin@demo.com', password_hash, roles['ADMIN'])
        )
        admin_id = cur.lastrowid
        print(f"   ✅ ADMIN: Admin User (Email: admin@demo.com, Pass: demo123)")
        
        # 5. ACCOUNTANT
        cur.execute(
            "INSERT INTO users (name, email, password_hash, role_id) VALUES (%s, %s, %s, %s)",
            ('Neha Gupta', 'accountant@demo.com', password_hash, roles['ACCOUNTANT'])
        )
        accountant_id = cur.lastrowid
        print(f"   ✅ ACCOUNTANT: Neha Gupta (Email: accountant@demo.com, Pass: demo123)")
        
        # ============================================
        # STEP 2: Create Loan Applications
        # ============================================
        print("\n💰 Creating 6 loan applications with different statuses...")
        
        # Loan 1: APPLIED (Pending Review)
        cur.execute("""
            INSERT INTO loans (borrower_id, principal, term_months, interest_rate, loan_type, status, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (borrower_ids[0], 100000, 12, 10.5, 'COMPOUND', 'APPLIED', datetime.now() - timedelta(hours=2)))
        loan1_id = cur.lastrowid
        print(f"   ✅ Loan #1: ₹1,00,000 (12 months) - APPLIED - Rajesh Kumar")
        
        # Loan 2: APPLIED (Pending Review)
        cur.execute("""
            INSERT INTO loans (borrower_id, principal, term_months, interest_rate, loan_type, status, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (borrower_ids[1], 250000, 24, 11.5, 'COMPOUND', 'APPLIED', datetime.now() - timedelta(hours=5)))
        loan2_id = cur.lastrowid
        print(f"   ✅ Loan #2: ₹2,50,000 (24 months) - APPLIED - Priya Sharma")
        
        # Loan 3: APPROVED (Awaiting Disbursement)
        cur.execute("""
            INSERT INTO loans (borrower_id, principal, term_months, interest_rate, loan_type, status, 
                             created_at, officer_notes, reviewed_at, reviewed_by)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (borrower_ids[2], 150000, 18, 10.75, 'COMPOUND', 'APPROVED', 
              datetime.now() - timedelta(days=1),
              'All documents verified. Good credit score. Approved.',
              datetime.now() - timedelta(hours=12),
              officer_id))
        loan3_id = cur.lastrowid
        
        # Generate EMI schedule for approved loan
        principal = Decimal('150000')
        term_months = 18
        rate = Decimal('10.75')
        monthly_rate = (rate / Decimal('100')) / Decimal('12')
        one_plus_r_pow_n = (Decimal('1') + monthly_rate) ** term_months
        numerator = principal * monthly_rate * one_plus_r_pow_n
        denominator = one_plus_r_pow_n - Decimal('1')
        emi_amount = (numerator / denominator).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        
        for i in range(1, term_months + 1):
            cur.execute("""
                INSERT INTO repayment_schedule (loan_id, due_date, emi_amount, status)
                VALUES (%s, DATE_ADD(CURRENT_DATE(), INTERVAL %s MONTH), %s, 'PENDING')
            """, (loan3_id, i, str(emi_amount)))
        
        print(f"   ✅ Loan #3: ₹1,50,000 (18 months) - APPROVED - Amit Patel")
        
        # Loan 4: DISBURSED (Active Loan)
        cur.execute("""
            INSERT INTO loans (borrower_id, principal, term_months, interest_rate, loan_type, status, 
                             created_at, officer_notes, reviewed_at, reviewed_by)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (borrower_ids[3], 75000, 12, 12.0, 'SIMPLE', 'DISBURSED',
              datetime.now() - timedelta(days=10),
              'Small business loan. Verified income sources.',
              datetime.now() - timedelta(days=8),
              officer_id))
        loan4_id = cur.lastrowid
        
        # Generate schedule for disbursed loan
        principal_simple = Decimal('75000')
        term_simple = 12
        rate_simple = Decimal('12.0')
        total_interest = principal_simple * (rate_simple / Decimal('100')) * (Decimal(term_simple) / Decimal('12'))
        total_amount = principal_simple + total_interest
        emi_simple = (total_amount / Decimal(term_simple)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        
        for i in range(1, term_simple + 1):
            status = 'PAID' if i <= 2 else 'PENDING'
            paid_date = datetime.now() - timedelta(days=(30 - i*30)) if i <= 2 else None
            cur.execute("""
                INSERT INTO repayment_schedule (loan_id, due_date, emi_amount, status, paid_date)
                VALUES (%s, DATE_ADD(CURRENT_DATE(), INTERVAL %s MONTH), %s, %s, %s)
            """, (loan4_id, i - 3, str(emi_simple), status, paid_date))
        
        print(f"   ✅ Loan #4: ₹75,000 (12 months) - DISBURSED - Sneha Reddy (2 EMIs paid)")
        
        # Loan 5: REJECTED
        cur.execute("""
            INSERT INTO loans (borrower_id, principal, term_months, interest_rate, loan_type, status, 
                             created_at, rejection_reason, reviewed_at, reviewed_by)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (borrower_ids[0], 500000, 36, 11.0, 'COMPOUND', 'REJECTED',
              datetime.now() - timedelta(days=3),
              'Requested loan amount exceeds 5x annual income. Monthly EMI would be 65% of income. Please apply for lower amount (max ₹2,00,000 recommended).',
              datetime.now() - timedelta(days=3),
              officer_id))
        loan5_id = cur.lastrowid
        print(f"   ✅ Loan #5: ₹5,00,000 (36 months) - REJECTED - Rajesh Kumar")
        
        # Loan 6: APPLIED (New Application)
        cur.execute("""
            INSERT INTO loans (borrower_id, principal, term_months, interest_rate, loan_type, status, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (borrower_ids[1], 50000, 6, 11.0, 'SIMPLE', 'APPLIED', datetime.now() - timedelta(minutes=30)))
        loan6_id = cur.lastrowid
        print(f"   ✅ Loan #6: ₹50,000 (6 months) - APPLIED - Priya Sharma")
        
        # ============================================
        # STEP 3: Add Some Documents
        # ============================================
        print("\n📄 Adding sample documents...")
        
        doc_types = ['aadhar_card.pdf', 'pan_card.pdf', 'salary_slip.pdf', 'bank_statement.pdf']
        for loan_id in [loan1_id, loan2_id, loan3_id, loan6_id]:
            for doc in doc_types[:3]:  # Add 3 docs per loan
                cur.execute("""
                    INSERT INTO loan_documents (loan_id, file_name, file_path, content_type, uploaded_at)
                    VALUES (%s, %s, %s, %s, %s)
                """, (loan_id, doc, f'/static/uploads/loan_{loan_id}_{doc}', 'application/pdf', datetime.now()))
        
        print(f"   ✅ Added documents for loans #1, #2, #3, #6")
        
        # ============================================
        # STEP 4: Add Ledger Entries
        # ============================================
        print("\n📒 Creating ledger entries...")
        
        # For disbursed loan
        cur.execute("""
            INSERT INTO ledger (loan_id, borrower_id, entry_type, amount, remarks, entry_date)
            VALUES (%s, %s, 'DISBURSEMENT', %s, 'Loan disbursed', %s)
        """, (loan4_id, borrower_ids[3], 75000, datetime.now() - timedelta(days=7)))
        
        # Add repayment entries
        cur.execute("""
            INSERT INTO ledger (loan_id, borrower_id, entry_type, amount, remarks, entry_date)
            VALUES (%s, %s, 'REPAYMENT', %s, 'EMI #1 payment', %s)
        """, (loan4_id, borrower_ids[3], float(emi_simple), datetime.now() - timedelta(days=37)))
        
        cur.execute("""
            INSERT INTO ledger (loan_id, borrower_id, entry_type, amount, remarks, entry_date)
            VALUES (%s, %s, 'REPAYMENT', %s, 'EMI #2 payment', %s)
        """, (loan4_id, borrower_ids[3], float(emi_simple), datetime.now() - timedelta(days=7)))
        
        print(f"   ✅ Created disbursement and repayment ledger entries")
    
    print("\n" + "="*60)
    print("✅ DEMO DATA CREATED SUCCESSFULLY!")
    print("="*60)
    
    print("\n🎯 LOGIN CREDENTIALS (All passwords: demo123):\n")
    print("📋 BORROWERS:")
    print("   • rajesh@demo.com   - Rajesh Kumar (Has 2 loans)")
    print("   • priya@demo.com    - Priya Sharma (Has 2 loans)")
    print("   • amit@demo.com     - Amit Patel (Has 1 approved loan)")
    print("   • sneha@demo.com    - Sneha Reddy (Has 1 active loan)")
    
    print("\n👨‍💼 LOAN OFFICER:")
    print("   • officer@demo.com  - Vikram Singh")
    
    print("\n💰 DISBURSEMENT OFFICER:")
    print("   • disburse@demo.com - Anjali Mehta")
    
    print("\n🔧 ADMIN:")
    print("   • admin@demo.com    - Admin User")
    
    print("\n📊 ACCOUNTANT:")
    print("   • accountant@demo.com - Neha Gupta")
    
    print("\n📊 LOAN APPLICATIONS SUMMARY:")
    print("   • 2 APPLIED (Pending review by officer)")
    print("   • 1 APPROVED (Awaiting disbursement)")
    print("   • 1 DISBURSED (Active with 2 EMIs paid)")
    print("   • 1 REJECTED (With detailed reason)")
    print("   • 1 APPLIED (Recent application)")
    
    print("\n🎊 YOUR HACKATHON DEMO IS READY!")
    print("   Access: http://localhost:5000")
    print("="*60)

except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
