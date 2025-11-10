#!/usr/bin/env python3
"""
Drop and recreate the database with correct schema
"""

import mysql.connector
from config import get_db_config

def reset_database():
    """Drop and recreate database"""
    db_config = get_db_config()
    
    try:
        print("🚀 Connecting to MySQL server...")
        connection = mysql.connector.connect(
            host=db_config['host'],
            user=db_config['user'],
            password=db_config['password'],
            auth_plugin=db_config['auth_plugin']
        )
        
        cursor = connection.cursor(buffered=True)
        
        print("🗑️  Dropping existing database (if any)...")
        cursor.execute("DROP DATABASE IF EXISTS loan_management")
        connection.commit()
        
        print("📖 Reading and executing COMPLETE_SETUP.sql...")
        # Read and execute the SQL file
        with open('sql/COMPLETE_SETUP.sql', 'r', encoding='utf-8') as file:
            sql_script = file.read()
        
        # Split by semicolon and execute each statement
        statements = [stmt.strip() for stmt in sql_script.split(';') if stmt.strip()]
        
        for statement in statements:
            if statement and not statement.startswith('--'):
                try:
                    cursor.execute(statement)
                    # Fetch results if available (for SELECT statements)
                    try:
                        if cursor.with_rows:
                            results = cursor.fetchall()
                            for row in results:
                                print(row)
                    except:
                        pass
                    connection.commit()  # Commit after each statement
                except Exception as e:
                    if "already exists" not in str(e).lower():
                        pass  # Ignore warnings
        
        # Close and reconnect to the specific database
        cursor.close()
        connection.close()
        
        print("👥 Inserting roles...")
        connection = mysql.connector.connect(
            host=db_config['host'],
            user=db_config['user'],
            password=db_config['password'],
            database='loan_management',
            auth_plugin=db_config['auth_plugin']
        )
        cursor = connection.cursor()
        cursor.execute("""
            INSERT INTO roles (role_id, role_name) VALUES 
            (1, 'BORROWER'),
            (2, 'LOAN_OFFICER'),
            (3, 'DISBURSEMENT_OFFICER'),
            (4, 'ACCOUNTANT'),
            (5, 'ADMIN')
        """)
        connection.commit()
        
        print("\n✅ Database reset completed successfully!")
        
        # Verify tables
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        print(f"📋 Tables: {[table[0] for table in tables]}")
        
        # Verify loans table structure
        print("\n🔍 Loans table structure:")
        cursor.execute("DESCRIBE loans")
        columns = cursor.fetchall()
        for col in columns:
            print(f"  {col[0]} - {col[1]}")
        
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
    print("=" * 60)
    print("     DATABASE RESET")
    print("=" * 60)
    if reset_database():
        print("\n🎉 Database is ready! You can now run the Flask app.")
    else:
        print("\n💥 Reset failed.")
