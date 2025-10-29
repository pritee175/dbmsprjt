#!/usr/bin/env python3
"""
Create a test borrower profile for testing the loan system
"""

import mysql.connector
from config import get_db_config
from werkzeug.security import generate_password_hash

def create_test_borrower():
    """Create a test borrower with profile"""
    db_config = get_db_config()
    
    try:
        connection = mysql.connector.connect(
            host=db_config['host'],
            user=db_config['user'],
            password=db_config['password'],
            database=db_config['database'],
            auth_plugin=db_config['auth_plugin']
        )
        
        cursor = connection.cursor()
        
        # Get BORROWER role_id
        cursor.execute("SELECT role_id FROM roles WHERE role_name = 'BORROWER'")
        role_result = cursor.fetchone()
        if not role_result:
            print("❌ BORROWER role not found!")
            return False
        
        role_id = role_result[0]
        
        # Create test user
        test_user = {
            'name': 'Test Borrower',
            'email': 'borrower@test.com',
            'password': 'password123',
            'role_id': role_id
        }
        
        password_hash = generate_password_hash(test_user['password'])
        
        # Insert user
        cursor.execute("""
            INSERT INTO users (name, email, password_hash, role_id) 
            VALUES (%s, %s, %s, %s)
        """, (test_user['name'], test_user['email'], password_hash, test_user['role_id']))
        
        user_id = cursor.lastrowid
        
        # Create borrower profile
        cursor.execute("""
            INSERT INTO borrowers (user_id, phone, address) 
            VALUES (%s, %s, %s)
        """, (user_id, '1234567890', '123 Test Street, Test City'))
        
        connection.commit()
        
        print("✅ Test borrower created successfully!")
        print(f"📧 Email: {test_user['email']}")
        print(f"🔑 Password: {test_user['password']}")
        print(f"👤 User ID: {user_id}")
        
    except mysql.connector.Error as err:
        if err.errno == 1062:  # Duplicate entry
            print("ℹ️ Test borrower already exists!")
            print("📧 Email: borrower@test.com")
            print("🔑 Password: password123")
        else:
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
    print("🚀 Creating test borrower...")
    success = create_test_borrower()
    if success:
        print("🎉 Test borrower ready!")
    else:
        print("💥 Setup failed. Please check the error messages above.")



