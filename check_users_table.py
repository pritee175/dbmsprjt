"""Check users table structure"""
from db import get_connection, init_connection_pool
from config import get_db_config

try:
    db_config = get_db_config()
    init_connection_pool(db_config)
    
    with get_connection() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("DESCRIBE users")
        columns = cur.fetchall()
        cur.close()
        
        print("✅ Users table columns:")
        for col in columns:
            print(f"   - {col['Field']} ({col['Type']})")
except Exception as e:
    print(f"❌ Error: {e}")
