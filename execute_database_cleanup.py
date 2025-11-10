#!/usr/bin/env python3
"""
Execute Database Cleanup Script
Safely removes unnecessary data and optimizes the database schema
"""

import mysql.connector
from config import get_db_config
import json
from datetime import datetime

def backup_before_cleanup():
    """Create a backup of tables before cleanup"""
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
        
        print("📦 Creating backup before cleanup...")
        
        # Tables to backup before dropping
        tables_to_backup = ['transaction_log', 'vw_transaction_stats']
        
        backup_info = {
            "timestamp": datetime.now().isoformat(),
            "backed_up_tables": {},
            "backup_status": "SUCCESS"
        }
        
        for table in tables_to_backup:
            try:
                # Check if table exists
                cursor.execute(f"SHOW TABLES LIKE '{table}'")
                if cursor.fetchone():
                    # Get table structure
                    cursor.execute(f"SHOW CREATE TABLE {table}")
                    create_statement = cursor.fetchone()[1]
                    
                    # Get table data
                    cursor.execute(f"SELECT * FROM {table}")
                    data = cursor.fetchall()
                    
                    backup_info["backed_up_tables"][table] = {
                        "create_statement": create_statement,
                        "row_count": len(data),
                        "data": [list(row) for row in data] if data else []
                    }
                    
                    print(f"  ✅ Backed up {table}: {len(data)} rows")
                else:
                    print(f"  ⚠️  Table {table} does not exist")
                    
            except Exception as e:
                print(f"  ❌ Error backing up {table}: {e}")
                backup_info["backup_status"] = "PARTIAL"
        
        # Save backup
        with open(f'database_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json', 'w') as f:
            json.dump(backup_info, f, indent=2, default=str)
        
        cursor.close()
        connection.close()
        
        print(f"📦 Backup completed: {backup_info['backup_status']}")
        return backup_info
        
    except Exception as e:
        print(f"❌ Backup failed: {e}")
        return None

def execute_cleanup():
    """Execute the database cleanup operations"""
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
        
        print("🧹 Executing database cleanup...")
        
        cleanup_operations = [
            {
                "name": "Drop transaction_log table",
                "sql": "DROP TABLE IF EXISTS transaction_log",
                "type": "DROP_TABLE"
            },
            {
                "name": "Drop vw_transaction_stats view",
                "sql": "DROP VIEW IF EXISTS vw_transaction_stats",
                "type": "DROP_VIEW"
            },
            {
                "name": "Drop dob column from borrowers",
                "sql": "ALTER TABLE borrowers DROP COLUMN IF EXISTS dob",
                "type": "DROP_COLUMN"
            }
        ]
        
        results = []
        
        for operation in cleanup_operations:
            try:
                print(f"  🔧 {operation['name']}...")
                cursor.execute(operation['sql'])
                connection.commit()
                results.append({
                    "operation": operation['name'],
                    "status": "SUCCESS",
                    "sql": operation['sql']
                })
                print(f"    ✅ Success")
                
            except Exception as e:
                print(f"    ❌ Failed: {e}")
                results.append({
                    "operation": operation['name'],
                    "status": "FAILED",
                    "error": str(e),
                    "sql": operation['sql']
                })
        
        cursor.close()
        connection.close()
        
        # Save cleanup results
        cleanup_report = {
            "timestamp": datetime.now().isoformat(),
            "operations": results,
            "success_count": len([r for r in results if r["status"] == "SUCCESS"]),
            "failure_count": len([r for r in results if r["status"] == "FAILED"])
        }
        
        with open(f'cleanup_execution_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json', 'w') as f:
            json.dump(cleanup_report, f, indent=2, default=str)
        
        print(f"\n📊 Cleanup Summary:")
        print(f"  ✅ Successful operations: {cleanup_report['success_count']}")
        print(f"  ❌ Failed operations: {cleanup_report['failure_count']}")
        
        return cleanup_report
        
    except Exception as e:
        print(f"❌ Cleanup execution failed: {e}")
        return None

def verify_cleanup():
    """Verify the cleanup was successful"""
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
        
        print("🔍 Verifying cleanup results...")
        
        # Check if unnecessary tables are gone
        cursor.execute("SHOW TABLES")
        current_tables = [table[0] for table in cursor.fetchall()]
        
        unnecessary_tables = ['transaction_log', 'vw_transaction_stats']
        remaining_unnecessary = [t for t in unnecessary_tables if t in current_tables]
        
        if remaining_unnecessary:
            print(f"  ⚠️  Still present: {', '.join(remaining_unnecessary)}")
        else:
            print(f"  ✅ All unnecessary tables removed")
        
        # Check if dob column is gone from borrowers
        cursor.execute("DESCRIBE borrowers")
        borrower_columns = [col[0] for col in cursor.fetchall()]
        
        if 'dob' in borrower_columns:
            print(f"  ⚠️  'dob' column still exists in borrowers table")
        else:
            print(f"  ✅ 'dob' column removed from borrowers table")
        
        # Get final database stats
        cursor.execute("SHOW TABLES")
        final_tables = cursor.fetchall()
        
        total_rows = 0
        for table in final_tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
            rows = cursor.fetchone()[0]
            total_rows += rows
        
        cursor.close()
        connection.close()
        
        verification_report = {
            "timestamp": datetime.now().isoformat(),
            "final_table_count": len(final_tables),
            "total_rows": total_rows,
            "remaining_unnecessary_tables": remaining_unnecessary,
            "dob_column_removed": 'dob' not in borrower_columns,
            "cleanup_successful": len(remaining_unnecessary) == 0 and 'dob' not in borrower_columns
        }
        
        print(f"\n📈 Final Database State:")
        print(f"  🗂️  Total Tables: {verification_report['final_table_count']}")
        print(f"  📊 Total Rows: {verification_report['total_rows']}")
        print(f"  🎯 Cleanup Successful: {verification_report['cleanup_successful']}")
        
        return verification_report
        
    except Exception as e:
        print(f"❌ Verification failed: {e}")
        return None

def main():
    """Main cleanup execution function"""
    print("🚀 Starting Database Cleanup Process...")
    print("=" * 50)
    
    # Step 1: Create backup
    backup_result = backup_before_cleanup()
    if not backup_result:
        print("❌ Backup failed. Aborting cleanup for safety.")
        return
    
    # Step 2: Execute cleanup
    cleanup_result = execute_cleanup()
    if not cleanup_result:
        print("❌ Cleanup execution failed.")
        return
    
    # Step 3: Verify results
    verification_result = verify_cleanup()
    
    # Final summary
    print(f"\n🎉 DATABASE CLEANUP COMPLETED!")
    print(f"📋 Summary:")
    if cleanup_result:
        print(f"  - {cleanup_result['success_count']} operations successful")
        print(f"  - {cleanup_result['failure_count']} operations failed")
    
    if verification_result:
        print(f"  - Final table count: {verification_result['final_table_count']}")
        print(f"  - Cleanup successful: {verification_result['cleanup_successful']}")
    
    print(f"\n💾 Reports saved with timestamp for reference")

if __name__ == "__main__":
    main()
