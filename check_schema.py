#!/usr/bin/env python3
"""
Check the loans table structure
"""

import mysql.connector
from config import get_db_config

def check_schema():
    """Check loans table structure"""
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
        
        # Describe loans table
        print("Loans table structure:")
        cursor.execute("DESCRIBE loans")
        columns = cursor.fetchall()
        for col in columns:
            print(f"  {col}")
        
        cursor.close()
        connection.close()
        
    except mysql.connector.Error as err:
        print(f"❌ Database error: {err}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    check_schema()
