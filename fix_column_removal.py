#!/usr/bin/env python3
"""
Fix the column removal that failed in cleanup
"""

import mysql.connector
from config import get_db_config

def remove_dob_column():
    """Remove the dob column from borrowers table"""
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
        
        # Check if dob column exists
        cursor.execute("DESCRIBE borrowers")
        columns = [col[0] for col in cursor.fetchall()]
        
        if 'dob' in columns:
            print("🔧 Removing 'dob' column from borrowers table...")
            cursor.execute("ALTER TABLE borrowers DROP COLUMN dob")
            connection.commit()
            print("✅ 'dob' column removed successfully")
        else:
            print("ℹ️  'dob' column does not exist in borrowers table")
        
        # Verify removal
        cursor.execute("DESCRIBE borrowers")
        final_columns = [col[0] for col in cursor.fetchall()]
        
        if 'dob' not in final_columns:
            print("✅ Verification: 'dob' column successfully removed")
        else:
            print("❌ Verification: 'dob' column still exists")
        
        print(f"📋 Final borrowers table columns: {', '.join(final_columns)}")
        
        cursor.close()
        connection.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    remove_dob_column()
