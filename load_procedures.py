#!/usr/bin/env python3
"""
Load SQL procedures and triggers for Loan Management System
"""

import mysql.connector
from config import get_db_config

def load_procedures():
    """Load SQL procedures and triggers"""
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
        with open('sql/triggers_and_procedures.sql', 'r', encoding='utf-8') as file:
            sql_script = file.read()
        
        # Split by delimiter and execute each statement
        statements = [stmt.strip() for stmt in sql_script.split('$$') if stmt.strip()]
        
        for statement in statements:
            if statement and not statement.startswith('--'):
                print(f"Executing procedure/trigger...")
                cursor.execute(statement)
        
        connection.commit()
        print("✅ SQL procedures and triggers loaded successfully!")
        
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
    print("🚀 Loading SQL procedures and triggers...")
    success = load_procedures()
    if success:
        print("🎉 SQL automation setup complete!")
    else:
        print("💥 Setup failed. Please check the error messages above.")



