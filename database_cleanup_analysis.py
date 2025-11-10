#!/usr/bin/env python3
"""
Database Cleanup Analysis Script
Compares required features vs actual database structure and identifies cleanup opportunities
"""

import mysql.connector
from config import get_db_config
import json
from datetime import datetime

def analyze_required_vs_actual():
    """Compare required tables/columns from backend queries vs actual database"""
    
    # Required tables and columns based on backend queries analysis
    required_schema = {
        "users": {
            "required_columns": ["user_id", "name", "email", "password_hash", "role_id"],
            "optional_columns": ["created_at"],
            "purpose": "Authentication and user management"
        },
        "roles": {
            "required_columns": ["role_id", "role_name"],
            "optional_columns": [],
            "purpose": "User role management"
        },
        "borrowers": {
            "required_columns": ["borrower_id", "user_id", "phone"],
            "optional_columns": ["address", "created_at"],
            "purpose": "Borrower profile management"
        },
        "loans": {
            "required_columns": ["loan_id", "borrower_id", "principal", "term_months", "interest_rate", "loan_type", "status", "created_at"],
            "optional_columns": ["disbursement_date", "officer_notes", "rejection_reason", "reviewed_at", "reviewed_by"],
            "purpose": "Loan application and management"
        },
        "loan_documents": {
            "required_columns": ["document_id", "loan_id", "file_name", "file_path"],
            "optional_columns": ["content_type", "uploaded_at"],
            "purpose": "Document management for loans"
        },
        "repayment_schedule": {
            "required_columns": ["schedule_id", "loan_id", "due_date", "emi_amount", "status"],
            "optional_columns": ["paid_date", "principal_component", "interest_component", "outstanding_principal"],
            "purpose": "EMI schedule management"
        },
        "repayments": {
            "required_columns": ["loan_id", "schedule_id", "amount_paid", "payment_mode"],
            "optional_columns": ["payment_date", "created_at", "repayment_id"],
            "purpose": "Payment tracking"
        },
        "penalties": {
            "required_columns": ["penalty_id", "loan_id", "penalty_amount", "reason"],
            "optional_columns": ["schedule_id", "applied_date"],
            "purpose": "Late payment penalties"
        },
        "ledger": {
            "required_columns": ["loan_id", "borrower_id", "entry_type", "amount", "remarks"],
            "optional_columns": ["ledger_id", "entry_date", "transaction_id"],
            "purpose": "Financial transaction ledger"
        }
    }
    
    # Load actual database structure
    with open('database_analysis_report.json', 'r') as f:
        actual_db = json.load(f)
    
    print("🔍 DATABASE CLEANUP ANALYSIS")
    print("=" * 50)
    
    cleanup_report = {
        "timestamp": datetime.now().isoformat(),
        "required_tables": list(required_schema.keys()),
        "actual_tables": list(actual_db["tables"].keys()),
        "unnecessary_tables": [],
        "missing_tables": [],
        "unnecessary_columns": {},
        "missing_columns": {},
        "empty_tables": [],
        "cleanup_recommendations": []
    }
    
    # 1. Identify unnecessary tables
    for table in actual_db["tables"]:
        if table not in required_schema:
            cleanup_report["unnecessary_tables"].append(table)
    
    # 2. Identify missing tables
    for table in required_schema:
        if table not in actual_db["tables"]:
            cleanup_report["missing_tables"].append(table)
    
    # 3. Analyze columns for existing tables
    for table in required_schema:
        if table in actual_db["tables"]:
            actual_columns = [col["name"] for col in actual_db["tables"][table]["columns"]]
            required_cols = required_schema[table]["required_columns"]
            optional_cols = required_schema[table]["optional_columns"]
            all_needed_cols = required_cols + optional_cols
            
            # Find unnecessary columns
            unnecessary_cols = [col for col in actual_columns if col not in all_needed_cols]
            if unnecessary_cols:
                cleanup_report["unnecessary_columns"][table] = unnecessary_cols
            
            # Find missing required columns
            missing_cols = [col for col in required_cols if col not in actual_columns]
            if missing_cols:
                cleanup_report["missing_columns"][table] = missing_cols
    
    # 4. Identify empty tables
    for table, info in actual_db["tables"].items():
        if info["row_count"] == 0:
            cleanup_report["empty_tables"].append(table)
    
    # 5. Generate cleanup recommendations
    recommendations = []
    
    if cleanup_report["unnecessary_tables"]:
        recommendations.append({
            "type": "DROP_TABLES",
            "action": f"Drop unnecessary tables: {', '.join(cleanup_report['unnecessary_tables'])}",
            "impact": "Remove unused database objects",
            "priority": "HIGH"
        })
    
    if cleanup_report["empty_tables"]:
        empty_required = [t for t in cleanup_report["empty_tables"] if t in required_schema]
        empty_unnecessary = [t for t in cleanup_report["empty_tables"] if t not in required_schema]
        
        if empty_unnecessary:
            recommendations.append({
                "type": "DROP_EMPTY_TABLES",
                "action": f"Drop empty unnecessary tables: {', '.join(empty_unnecessary)}",
                "impact": "Clean up empty unused tables",
                "priority": "MEDIUM"
            })
        
        if empty_required:
            recommendations.append({
                "type": "KEEP_EMPTY_REQUIRED",
                "action": f"Keep empty required tables: {', '.join(empty_required)}",
                "impact": "These are needed for application functionality",
                "priority": "INFO"
            })
    
    for table, cols in cleanup_report["unnecessary_columns"].items():
        recommendations.append({
            "type": "DROP_COLUMNS",
            "action": f"Drop unnecessary columns from {table}: {', '.join(cols)}",
            "impact": "Reduce table complexity and storage",
            "priority": "MEDIUM"
        })
    
    for table, cols in cleanup_report["missing_columns"].items():
        recommendations.append({
            "type": "ADD_COLUMNS",
            "action": f"Add missing required columns to {table}: {', '.join(cols)}",
            "impact": "Fix application functionality",
            "priority": "HIGH"
        })
    
    cleanup_report["cleanup_recommendations"] = recommendations
    
    # Print analysis results
    print(f"\n📊 ANALYSIS RESULTS:")
    print(f"  ✅ Required Tables: {len(cleanup_report['required_tables'])}")
    print(f"  🗂️  Actual Tables: {len(cleanup_report['actual_tables'])}")
    print(f"  ❌ Unnecessary Tables: {len(cleanup_report['unnecessary_tables'])}")
    print(f"  ⚠️  Missing Tables: {len(cleanup_report['missing_tables'])}")
    print(f"  📭 Empty Tables: {len(cleanup_report['empty_tables'])}")
    
    if cleanup_report["unnecessary_tables"]:
        print(f"\n🗑️  UNNECESSARY TABLES:")
        for table in cleanup_report["unnecessary_tables"]:
            table_info = actual_db["tables"][table]
            print(f"  - {table}: {table_info['row_count']} rows, {table_info['size_mb']} MB")
    
    if cleanup_report["missing_tables"]:
        print(f"\n⚠️  MISSING TABLES:")
        for table in cleanup_report["missing_tables"]:
            print(f"  - {table}: {required_schema[table]['purpose']}")
    
    if cleanup_report["unnecessary_columns"]:
        print(f"\n🔧 UNNECESSARY COLUMNS:")
        for table, cols in cleanup_report["unnecessary_columns"].items():
            print(f"  - {table}: {', '.join(cols)}")
    
    if cleanup_report["empty_tables"]:
        print(f"\n📭 EMPTY TABLES:")
        for table in cleanup_report["empty_tables"]:
            status = "REQUIRED" if table in required_schema else "UNNECESSARY"
            print(f"  - {table}: {status}")
    
    print(f"\n🎯 CLEANUP RECOMMENDATIONS:")
    for i, rec in enumerate(recommendations, 1):
        print(f"  {i}. [{rec['priority']}] {rec['action']}")
        print(f"     Impact: {rec['impact']}")
    
    # Save cleanup report
    with open('database_cleanup_report.json', 'w') as f:
        json.dump(cleanup_report, f, indent=2, default=str)
    
    print(f"\n💾 Cleanup report saved to: database_cleanup_report.json")
    
    return cleanup_report

def generate_cleanup_sql(cleanup_report):
    """Generate SQL commands for database cleanup"""
    
    sql_commands = []
    
    # Drop unnecessary tables
    for table in cleanup_report["unnecessary_tables"]:
        sql_commands.append(f"-- Drop unnecessary table: {table}")
        sql_commands.append(f"DROP TABLE IF EXISTS {table};")
        sql_commands.append("")
    
    # Drop unnecessary columns
    for table, cols in cleanup_report["unnecessary_columns"].items():
        sql_commands.append(f"-- Drop unnecessary columns from {table}")
        for col in cols:
            sql_commands.append(f"ALTER TABLE {table} DROP COLUMN IF EXISTS {col};")
        sql_commands.append("")
    
    # Generate cleanup SQL file
    cleanup_sql = "\n".join(sql_commands)
    
    with open('database_cleanup.sql', 'w') as f:
        f.write("-- Database Cleanup SQL Script\n")
        f.write(f"-- Generated on: {datetime.now().isoformat()}\n")
        f.write("-- WARNING: Review carefully before executing!\n\n")
        f.write(cleanup_sql)
    
    print(f"📝 Cleanup SQL script generated: database_cleanup.sql")
    
    return cleanup_sql

if __name__ == "__main__":
    print("🚀 Starting Database Cleanup Analysis...")
    
    try:
        cleanup_report = analyze_required_vs_actual()
        
        if cleanup_report:
            cleanup_sql = generate_cleanup_sql(cleanup_report)
            print(f"\n✅ Cleanup analysis completed successfully!")
            print(f"\n📋 Summary:")
            print(f"  - {len(cleanup_report['unnecessary_tables'])} unnecessary tables found")
            print(f"  - {sum(len(cols) for cols in cleanup_report['unnecessary_columns'].values())} unnecessary columns found")
            print(f"  - {len(cleanup_report['cleanup_recommendations'])} recommendations generated")
        else:
            print(f"\n❌ Cleanup analysis failed!")
            
    except Exception as e:
        print(f"❌ Error during analysis: {e}")
