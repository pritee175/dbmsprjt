#!/usr/bin/env python3
"""
Run the COMPLETE_SETUP.sql script to set up the database
"""

import mysql.connector
from config import get_db_config

def run_setup():
    """Execute COMPLETE_SETUP.sql"""
    db_config = get_db_config()
    
    try:
        print("🚀 Connecting to MySQL server...")
        # Connect to MySQL server (without specifying database)
        connection = mysql.connector.connect(
            host=db_config['host'],
            user=db_config['user'],
            password=db_config['password'],
            auth_plugin=db_config['auth_plugin']
        )
        
        cursor = connection.cursor()
        
        print("📖 Reading COMPLETE_SETUP.sql...")
        # Read and execute the SQL file
        with open('sql/COMPLETE_SETUP.sql', 'r', encoding='utf-8') as file:
            sql_script = file.read()
        
        # Split by semicolon and execute each statement
        statements = [stmt.strip() for stmt in sql_script.split(';') if stmt.strip()]
        
        print("⚙️  Executing SQL statements...")
        for statement in statements:
            if statement and not statement.startswith('--'):
                try:
                    cursor.execute(statement)
                    # Fetch results if available (for SELECT statements)
                    if cursor.with_rows:
                        results = cursor.fetchall()
                        for row in results:
                            print(row)
                except Exception as e:
                    if "already exists" not in str(e).lower():
                        print(f"Warning: {e}")
        
        connection.commit()
        print("\n✅ Database setup completed successfully!")
        
        # Verify database was created
        cursor.execute("USE loan_management")
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        print(f"📋 Created {len(tables)} tables: {[table[0] for table in tables]}")
        
        # Check roles
        cursor.execute("SELECT * FROM roles")
        roles = cursor.fetchall()
        print(f"👥 {len(roles)} Roles installed")
        
    except mysql.connector.Error as err:
        print(f"❌ Database error: {err}")
        print("\n💡 Tips:")
        print("   - Make sure MySQL is running")
        print("   - Check your password in config.py (default: 'root@123')")
        print("   - Verify MySQL user 'root' has necessary privileges")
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
    print("=" * 60)
    print("     LOAN MANAGEMENT SYSTEM - DATABASE SETUP")
    print("=" * 60)
    success = run_setup()
    if success:
        print("\n🎉 Setup complete! You can now run the Flask app with: py app.py")
    else:
        print("\n💥 Setup failed. Please check the error messages above.")
