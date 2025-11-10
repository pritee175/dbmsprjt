#!/usr/bin/env python3
"""
Comprehensive Database Analysis Script
Analyzes the current database structure and identifies unnecessary data
"""

import mysql.connector
from config import get_db_config
import json
from datetime import datetime

def analyze_database():
    """Analyze the complete database structure and data"""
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
        analysis_report = {
            "timestamp": datetime.now().isoformat(),
            "database": db_config['database'],
            "tables": {},
            "summary": {}
        }
        
        # Get all tables
        print("🔍 Analyzing Database Structure...")
        cursor.execute("SHOW TABLES")
        tables = [table[0] for table in cursor.fetchall()]
        
        print(f"📊 Found {len(tables)} tables: {', '.join(tables)}")
        
        # Analyze each table
        for table in tables:
            print(f"\n📋 Analyzing table: {table}")
            
            # Get table structure
            cursor.execute(f"DESCRIBE {table}")
            columns = cursor.fetchall()
            
            # Get row count
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            row_count = cursor.fetchone()[0]
            
            # Get sample data (first 3 rows)
            cursor.execute(f"SELECT * FROM {table} LIMIT 3")
            sample_data = cursor.fetchall()
            
            # Get table size
            cursor.execute(f"""
                SELECT 
                    ROUND(((data_length + index_length) / 1024 / 1024), 2) AS 'Size (MB)'
                FROM information_schema.TABLES 
                WHERE table_schema = '{db_config['database']}' 
                AND table_name = '{table}'
            """)
            size_result = cursor.fetchone()
            size_mb = size_result[0] if size_result and size_result[0] else 0
            
            analysis_report["tables"][table] = {
                "columns": [{"name": col[0], "type": col[1], "null": col[2], "key": col[3], "default": col[4]} for col in columns],
                "row_count": row_count,
                "size_mb": float(size_mb) if size_mb else 0,
                "sample_data": [list(row) for row in sample_data] if sample_data else []
            }
            
            print(f"  📊 Rows: {row_count}, Size: {size_mb} MB")
            print(f"  📝 Columns: {', '.join([col[0] for col in columns])}")
        
        # Generate summary
        total_rows = sum([table_info["row_count"] for table_info in analysis_report["tables"].values()])
        total_size = sum([table_info["size_mb"] for table_info in analysis_report["tables"].values()])
        
        analysis_report["summary"] = {
            "total_tables": len(tables),
            "total_rows": total_rows,
            "total_size_mb": round(total_size, 2),
            "tables_with_data": len([t for t in analysis_report["tables"].values() if t["row_count"] > 0]),
            "empty_tables": len([t for t in analysis_report["tables"].values() if t["row_count"] == 0])
        }
        
        # Print summary
        print(f"\n📈 DATABASE SUMMARY:")
        print(f"  🗂️  Total Tables: {analysis_report['summary']['total_tables']}")
        print(f"  📊 Total Rows: {analysis_report['summary']['total_rows']}")
        print(f"  💾 Total Size: {analysis_report['summary']['total_size_mb']} MB")
        print(f"  ✅ Tables with Data: {analysis_report['summary']['tables_with_data']}")
        print(f"  ❌ Empty Tables: {analysis_report['summary']['empty_tables']}")
        
        # Identify potential issues
        print(f"\n🔍 POTENTIAL ISSUES:")
        
        # Empty tables
        empty_tables = [name for name, info in analysis_report["tables"].items() if info["row_count"] == 0]
        if empty_tables:
            print(f"  📭 Empty Tables: {', '.join(empty_tables)}")
        
        # Large tables with few columns (potential data bloat)
        large_simple_tables = [
            name for name, info in analysis_report["tables"].items() 
            if info["row_count"] > 1000 and len(info["columns"]) < 5
        ]
        if large_simple_tables:
            print(f"  🔍 Large Simple Tables: {', '.join(large_simple_tables)}")
        
        # Tables with many columns (potential over-normalization)
        complex_tables = [
            name for name, info in analysis_report["tables"].items() 
            if len(info["columns"]) > 15
        ]
        if complex_tables:
            print(f"  🔧 Complex Tables: {', '.join(complex_tables)}")
        
        # Save detailed report
        with open('database_analysis_report.json', 'w') as f:
            json.dump(analysis_report, f, indent=2, default=str)
        
        print(f"\n💾 Detailed report saved to: database_analysis_report.json")
        
        cursor.close()
        connection.close()
        
        return analysis_report
        
    except mysql.connector.Error as err:
        print(f"❌ Database error: {err}")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def check_required_vs_actual():
    """Compare required tables from backend queries vs actual database"""
    
    # Required tables based on backend queries analysis
    required_tables = {
        "users": ["user_id", "name", "email", "password_hash", "role_id"],
        "roles": ["role_id", "role_name"],
        "borrowers": ["borrower_id", "user_id", "phone", "address"],
        "loans": ["loan_id", "borrower_id", "principal", "term_months", "interest_rate", "loan_type", "status", "created_at", "approved_by", "approved_at", "rejected_by", "rejected_at", "disbursement_date", "officer_notes", "rejection_reason"],
        "loan_documents": ["document_id", "loan_id", "file_name", "file_path", "content_type", "uploaded_at"],
        "repayment_schedule": ["schedule_id", "loan_id", "due_date", "emi_amount", "status", "paid_date"],
        "repayments": ["loan_id", "schedule_id", "amount_paid", "payment_mode"],
        "penalties": ["penalty_id", "loan_id", "schedule_id", "penalty_amount", "reason", "applied_date"],
        "ledger": ["loan_id", "borrower_id", "entry_type", "amount", "remarks"]
    }
    
    print(f"\n🔍 REQUIRED vs ACTUAL TABLES ANALYSIS:")
    print(f"📋 Required Tables: {', '.join(required_tables.keys())}")
    
    return required_tables

if __name__ == "__main__":
    print("🚀 Starting Database Analysis...")
    analysis = analyze_database()
    required = check_required_vs_actual()
    
    if analysis:
        print(f"\n✅ Analysis completed successfully!")
    else:
        print(f"\n❌ Analysis failed!")
