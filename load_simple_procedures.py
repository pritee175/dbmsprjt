#!/usr/bin/env python3
"""
Load simple SQL procedures for Loan Management System
"""

import mysql.connector
from config import get_db_config

def load_procedures():
    """Load SQL procedures"""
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
        
        # Read and execute the SQL file
        with open('sql/simple_procedures.sql', 'r', encoding='utf-8') as file:
            sql_script = file.read()
        
        # Execute the entire script
        for result in cursor.execute(sql_script, multi=True):
            if result.with_rows:
                result.fetchall()
        
        connection.commit()
        print("✅ SQL procedures loaded successfully!")
        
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
    print("🚀 Loading SQL procedures...")
    success = load_procedures()
    if success:
        print("🎉 SQL procedures setup complete!")
    else:
        print("💥 Setup failed. Please check the error messages above.")



