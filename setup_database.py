#!/usr/bin/env python3
"""
Database setup script for Loan Management System
Creates all required tables and inserts default data
"""

import mysql.connector
from config import get_db_config

def setup_database():
    """Create database tables and insert default data"""
    db_config = get_db_config()
    
    try:
        # Connect to MySQL server (without specifying database)
        connection = mysql.connector.connect(
            host=db_config['host'],
            user=db_config['user'],
            password=db_config['password'],
            auth_plugin=db_config['auth_plugin']
        )
        
        cursor = connection.cursor()
        
        # Read and execute the SQL file
        with open('sql/create_tables.sql', 'r', encoding='utf-8') as file:
            sql_script = file.read()
        
        # Split by semicolon and execute each statement
        statements = [stmt.strip() for stmt in sql_script.split(';') if stmt.strip()]
        
        for statement in statements:
            if statement:
                print(f"Executing: {statement[:50]}...")
                cursor.execute(statement)
        
        connection.commit()
        print("✅ Database setup completed successfully!")
        
        # Verify tables were created
        cursor.execute("USE loanmng")
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        print(f"📋 Created tables: {[table[0] for table in tables]}")
        
        # Check roles
        cursor.execute("SELECT * FROM roles")
        roles = cursor.fetchall()
        print(f"👥 Roles: {[role[1] for role in roles]}")
        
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
    print("🚀 Setting up Loan Management System Database...")
    success = setup_database()
    if success:
        print("🎉 Setup complete! You can now run the Flask app.")
    else:
        print("💥 Setup failed. Please check the error messages above.")




