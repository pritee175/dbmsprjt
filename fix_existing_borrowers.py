"""
Script to create borrower profiles for existing users who don't have one
"""
from db import get_connection, init_connection_pool
from config import get_db_config

def fix_existing_borrowers():
    """Create borrower profiles for users with BORROWER role who don't have a profile"""
    db_config = get_db_config()
    init_connection_pool(db_config)
    
    with get_connection() as cnx:
        cur = cnx.cursor(dictionary=True)
        
        # Find users with BORROWER role who don't have a borrower profile
        cur.execute("""
            SELECT u.user_id, u.name, u.email
            FROM users u
            JOIN roles r ON u.role_id = r.role_id
            LEFT JOIN borrowers b ON u.user_id = b.user_id
            WHERE r.role_name = 'BORROWER' AND b.borrower_id IS NULL
        """)
        users_without_profile = cur.fetchall()
        
        if not users_without_profile:
            print("✓ All borrower users already have profiles!")
            return
        
        print(f"Found {len(users_without_profile)} users without borrower profiles:")
        for user in users_without_profile:
            print(f"  - {user['name']} ({user['email']})")
        
        # Create borrower profiles
        for user in users_without_profile:
            default_phone = f"000000{user['user_id']:04d}"  # Generate unique default phone
            cur.execute(
                "INSERT INTO borrowers (user_id, phone) VALUES (%s, %s)",
                (user['user_id'], default_phone)
            )
            print(f"✓ Created borrower profile for {user['name']} with phone {default_phone}")
        
        cnx.commit()
        print(f"\n✓ Successfully created {len(users_without_profile)} borrower profiles!")
        print("Note: Users should update their phone numbers in their profile.")

if __name__ == '__main__':
    fix_existing_borrowers()
