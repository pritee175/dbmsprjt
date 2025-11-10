#!/usr/bin/env python3
"""
Insert roles into the database
"""

import mysql.connector
from config import get_db_config

def insert_roles():
    """Insert default roles"""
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
        
        # Check current roles
        cursor.execute("SELECT * FROM roles")
        existing_roles = cursor.fetchall()
        print(f"Current roles: {len(existing_roles)}")
        
        if len(existing_roles) == 0:
            print("Inserting roles...")
            # Insert roles
            cursor.execute("""
                INSERT INTO roles (role_id, role_name) VALUES 
                (1, 'BORROWER'),
                (2, 'LOAN_OFFICER'),
                (3, 'DISBURSEMENT_OFFICER'),
                (4, 'ACCOUNTANT'),
                (5, 'ADMIN')
            """)
            connection.commit()
            print("✅ Roles inserted successfully!")
            
            # Verify
            cursor.execute("SELECT * FROM roles")
            roles = cursor.fetchall()
            print(f"Total roles: {len(roles)}")
            for role in roles:
                print(f"  - {role}")
        else:
            print("✅ Roles already exist:")
            for role in existing_roles:
                print(f"  - {role}")
        
        cursor.close()
        connection.close()
        return True
        
    except mysql.connector.Error as err:
        print(f"❌ Database error: {err}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    insert_roles()
