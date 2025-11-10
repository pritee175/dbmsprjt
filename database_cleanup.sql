-- Database Cleanup SQL Script
-- Generated on: 2025-11-03T19:31:00.292929
-- WARNING: Review carefully before executing!

-- Drop unnecessary table: transaction_log
DROP TABLE IF EXISTS transaction_log;

-- Drop unnecessary table: vw_transaction_stats
DROP TABLE IF EXISTS vw_transaction_stats;

-- Drop unnecessary columns from borrowers
ALTER TABLE borrowers DROP COLUMN IF EXISTS dob;
