"""Add officer review fields to loans table"""
from db import get_connection, init_connection_pool
from config import get_db_config

# MySQL doesn't support IF NOT EXISTS in ALTER TABLE, so we'll try-catch each
sqls = [
    "ALTER TABLE loans ADD COLUMN officer_notes TEXT",
    "ALTER TABLE loans ADD COLUMN rejection_reason TEXT",
    "ALTER TABLE loans ADD COLUMN reviewed_at TIMESTAMP NULL",
    "ALTER TABLE loans ADD COLUMN reviewed_by INT NULL"
]

try:
    # Initialize connection pool
    db_config = get_db_config()
    init_connection_pool(db_config)
    
    with get_connection() as conn:
        cur = conn.cursor()
        added = []
        for sql in sqls:
            try:
                cur.execute(sql)
                conn.commit()
                added.append(sql.split("ADD COLUMN ")[1].split(" ")[0])
            except Exception as e:
                if "Duplicate column name" in str(e):
                    continue  # Column already exists
                else:
                    print(f"⚠️  Error with {sql}: {e}")
        cur.close()
        if added:
            print("✅ Database schema updated successfully!")
            print(f"Added columns: {', '.join(added)}")
        else:
            print("ℹ️  All columns already exist")
except Exception as e:
    print(f"❌ Error: {e}")
