#!/usr/bin/env python3
"""
Seed roles in the loan_management database
"""

import mysql.connector
from config import get_db_config

def seed_roles():
    """Insert default roles into the database"""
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
        
        # Insert roles
        roles = [
            ('BORROWER',),
            ('LOAN_OFFICER',),
            ('DISBURSEMENT_OFFICER',),
            ('ACCOUNTANT',),
            ('ADMIN',)
        ]
        
        cursor.executemany("INSERT IGNORE INTO roles (role_name) VALUES (%s)", roles)
        connection.commit()
        
        print("✅ Roles seeded successfully!")
        
        # Verify roles
        cursor.execute("SELECT * FROM roles")
        roles = cursor.fetchall()
        print(f"👥 Available roles: {[role[1] for role in roles]}")
        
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
    print("🚀 Seeding roles in loan_management database...")
    success = seed_roles()
    if success:
        print("🎉 Roles setup complete!")
    else:
        print("💥 Setup failed. Please check the error messages above.")



