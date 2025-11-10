#!/usr/bin/env python3
import mysql.connector
from config import get_db_config

db_config = get_db_config()
try:
    conn = mysql.connector.connect(
        host=db_config['host'],
        user=db_config['user'],
        password=db_config['password'],
        database=db_config['database'],
        auth_plugin=db_config['auth_plugin']
    )
    cur = conn.cursor()
    cur.execute("SHOW TABLES")
    tables = cur.fetchall()
    cur.execute("SELECT COUNT(*) FROM roles")
    roles_count = cur.fetchone()[0]
    print(f"✅ Database ready! Tables: {len(tables)}, Roles: {roles_count}")
    cur.close()
    conn.close()
except Exception as e:
    print(f"❌ Database not ready: {e}")
