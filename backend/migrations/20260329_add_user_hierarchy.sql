ALTER TABLE users
ADD COLUMN IF NOT EXISTS manager_id UUID NULL REFERENCES users(id);

ALTER TABLE approval_steps
ADD COLUMN IF NOT EXISTS source VARCHAR(20) NOT NULL DEFAULT 'rule';

UPDATE approval_steps
SET source = 'rule'
WHERE source IS NULL;
