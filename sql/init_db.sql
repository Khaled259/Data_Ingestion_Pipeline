-- Create the Clean Table
CREATE TABLE IF NOT EXISTS user_records (
    id INT PRIMARY KEY,
    full_name VARCHAR(100),
    email VARCHAR(100),
    age INT,
    city VARCHAR(50),
    signup_date DATE
);

-- Create the Quarantine Table (Note: All columns are text to prevent insertion errors)
CREATE TABLE IF NOT EXISTS quarantine_records (
    raw_data JSONB,             -- Store the original bad row as JSON
    rejection_reason TEXT,      -- Why did Pydantic reject it?
    ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
