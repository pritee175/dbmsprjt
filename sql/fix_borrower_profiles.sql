-- ================================================
-- FIX EXISTING BORROWER PROFILES
-- Run this script in MySQL Workbench to fix existing users
-- ================================================

USE loan_management;

-- Step 1: Check which users don't have borrower profiles
SELECT 
    u.user_id, 
    u.name, 
    u.email,
    r.role_name,
    CASE 
        WHEN b.borrower_id IS NULL THEN 'MISSING PROFILE ❌'
        ELSE 'HAS PROFILE ✓'
    END AS profile_status
FROM users u
JOIN roles r ON u.role_id = r.role_id
LEFT JOIN borrowers b ON u.user_id = b.user_id
WHERE r.role_name = 'BORROWER';

-- Step 2: Create borrower profiles for users who don't have one
INSERT INTO borrowers (user_id, phone)
SELECT 
    u.user_id,
    CONCAT('0000000', LPAD(u.user_id, 3, '0')) AS default_phone
FROM users u
JOIN roles r ON u.role_id = r.role_id
LEFT JOIN borrowers b ON u.user_id = b.user_id
WHERE r.role_name = 'BORROWER' 
  AND b.borrower_id IS NULL;

-- Step 3: Verify all borrowers now have profiles
SELECT 
    u.user_id, 
    u.name, 
    u.email,
    b.borrower_id,
    b.phone,
    'FIXED ✓' AS status
FROM users u
JOIN roles r ON u.role_id = r.role_id
JOIN borrowers b ON u.user_id = b.user_id
WHERE r.role_name = 'BORROWER';

SELECT '✓ All borrower profiles have been created!' AS result;
