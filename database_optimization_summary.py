#!/usr/bin/env python3
"""
Database Optimization Summary
Shows the benefits and impact of database cleanup
"""

import json
from datetime import datetime

def generate_optimization_summary():
    """Generate a comprehensive optimization summary"""
    
    print("📊 DATABASE OPTIMIZATION SUMMARY")
    print("=" * 50)
    
    # Load analysis reports
    try:
        with open('database_analysis_report.json', 'r') as f:
            original_analysis = json.load(f)
        
        with open('database_cleanup_report.json', 'r') as f:
            cleanup_report = json.load(f)
    except FileNotFoundError as e:
        print(f"❌ Required report file not found: {e}")
        return
    
    # Calculate optimization benefits
    original_tables = len(original_analysis["tables"])
    unnecessary_tables = len(cleanup_report["unnecessary_tables"])
    optimized_tables = original_tables - unnecessary_tables
    
    original_size = original_analysis["summary"]["total_size_mb"]
    unnecessary_size = sum([
        original_analysis["tables"][table]["size_mb"] 
        for table in cleanup_report["unnecessary_tables"]
    ])
    optimized_size = original_size - unnecessary_size
    
    # Count unnecessary columns
    total_unnecessary_columns = sum([
        len(cols) for cols in cleanup_report["unnecessary_columns"].values()
    ])
    
    print(f"🎯 OPTIMIZATION IMPACT:")
    print(f"  📊 Tables: {original_tables} → {optimized_tables} ({unnecessary_tables} removed)")
    print(f"  💾 Size: {original_size:.2f} MB → {optimized_size:.2f} MB ({unnecessary_size:.2f} MB saved)")
    print(f"  🔧 Columns: {total_unnecessary_columns} unnecessary columns identified")
    print(f"  📈 Space Reduction: {(unnecessary_size/original_size*100):.1f}%")
    
    print(f"\n🗑️  ITEMS TO REMOVE:")
    
    # Unnecessary tables
    if cleanup_report["unnecessary_tables"]:
        print(f"  📋 Tables to Drop:")
        for table in cleanup_report["unnecessary_tables"]:
            table_info = original_analysis["tables"][table]
            print(f"    - {table}: {table_info['row_count']} rows, {table_info['size_mb']:.2f} MB")
            print(f"      Reason: Not used in any backend queries")
    
    # Unnecessary columns
    if cleanup_report["unnecessary_columns"]:
        print(f"  🔧 Columns to Drop:")
        for table, cols in cleanup_report["unnecessary_columns"].items():
            print(f"    - {table}: {', '.join(cols)}")
            print(f"      Reason: Not referenced in backend application logic")
    
    print(f"\n✅ TABLES TO KEEP:")
    required_tables_with_data = []
    required_tables_empty = []
    
    for table in cleanup_report["required_tables"]:
        if table in original_analysis["tables"]:
            table_info = original_analysis["tables"][table]
            if table_info["row_count"] > 0:
                required_tables_with_data.append((table, table_info))
            else:
                required_tables_empty.append((table, table_info))
    
    if required_tables_with_data:
        print(f"  📊 Active Tables (with data):")
        for table, info in required_tables_with_data:
            print(f"    - {table}: {info['row_count']} rows, {info['size_mb']:.2f} MB")
    
    if required_tables_empty:
        print(f"  📭 Required Empty Tables:")
        for table, info in required_tables_empty:
            print(f"    - {table}: Ready for future data")
    
    print(f"\n🔍 FEATURE ALIGNMENT:")
    
    # Map tables to features
    table_features = {
        "users": "User Authentication & Management",
        "roles": "Role-Based Access Control",
        "borrowers": "Borrower Profile Management",
        "loans": "Loan Application & Lifecycle",
        "loan_documents": "Document Upload & Storage",
        "repayment_schedule": "EMI Schedule Generation",
        "repayments": "Payment Processing & Tracking",
        "penalties": "Late Payment Management",
        "ledger": "Financial Transaction Ledger"
    }
    
    for table, feature in table_features.items():
        if table in original_analysis["tables"]:
            table_info = original_analysis["tables"][table]
            status = "✅ ACTIVE" if table_info["row_count"] > 0 else "📭 READY"
            print(f"  {status} {table}: {feature}")
    
    print(f"\n🎯 CLEANUP RECOMMENDATIONS:")
    for i, rec in enumerate(cleanup_report["cleanup_recommendations"], 1):
        priority_icon = {"HIGH": "🔴", "MEDIUM": "🟡", "LOW": "🟢", "INFO": "ℹ️"}
        icon = priority_icon.get(rec["priority"], "📋")
        print(f"  {i}. {icon} [{rec['priority']}] {rec['action']}")
    
    print(f"\n📋 EXECUTION PLAN:")
    print(f"  1. 📦 Create backup of existing data")
    print(f"  2. 🗑️  Drop unnecessary tables: {', '.join(cleanup_report['unnecessary_tables'])}")
    print(f"  3. 🔧 Remove unnecessary columns")
    print(f"  4. 🔍 Verify cleanup completion")
    print(f"  5. 📊 Measure performance improvements")
    
    # Generate optimization report
    optimization_summary = {
        "timestamp": datetime.now().isoformat(),
        "original_state": {
            "tables": original_tables,
            "size_mb": original_size,
            "total_rows": original_analysis["summary"]["total_rows"]
        },
        "optimized_state": {
            "tables": optimized_tables,
            "size_mb": optimized_size,
            "space_saved_mb": unnecessary_size,
            "space_reduction_percent": round(unnecessary_size/original_size*100, 1)
        },
        "cleanup_items": {
            "tables_to_drop": cleanup_report["unnecessary_tables"],
            "columns_to_drop": cleanup_report["unnecessary_columns"],
            "total_unnecessary_columns": total_unnecessary_columns
        },
        "feature_alignment": table_features,
        "recommendations": cleanup_report["cleanup_recommendations"]
    }
    
    # Save optimization summary
    with open('database_optimization_summary.json', 'w') as f:
        json.dump(optimization_summary, f, indent=2, default=str)
    
    print(f"\n💾 Optimization summary saved to: database_optimization_summary.json")
    
    return optimization_summary

if __name__ == "__main__":
    generate_optimization_summary()
