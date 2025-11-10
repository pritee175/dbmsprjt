-- Add fields for officer review process
ALTER TABLE loans 
ADD COLUMN IF NOT EXISTS officer_notes TEXT COMMENT 'Notes from loan officer',
ADD COLUMN IF NOT EXISTS rejection_reason TEXT COMMENT 'Reason for rejection',
ADD COLUMN IF NOT EXISTS reviewed_at TIMESTAMP NULL COMMENT 'When loan was reviewed',
ADD COLUMN IF NOT EXISTS reviewed_by INT NULL COMMENT 'User ID of reviewing officer';
