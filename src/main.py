import pandas as pd
import json
from sqlalchemy import create_engine ,text
from pydantic import ValidationError
from models import UserRecordSchema

# --- CONFIGURATION ---
# Replace with your actual database string. 
# For SQLite use: 'sqlite:///project_data.db'
# For Postgres use: 'postgresql://user:password@localhost:5432/dbname'
DB_CONNECTION_STRING = 'sqlite:///project_data.db' 

def process_data(file_path):
    print(f"--- Starting Ingestion for {file_path} ---")
    
    # 1. Load Data
    df = pd.read_csv(file_path)
    total_records = len(df)
    
    valid_records = []
    quarantine_records = []

    # 2. Iterate and Validate
    # Note: For millions of rows, we might use pandera or specialized approaches, 
    # but row-iteration is fine for demonstrating logic < 100k rows.
    for _, row in df.iterrows():
        record_dict = row.to_dict()
        
        try:
            # Attempt to Validate against Pydantic Model
            valid_user = UserRecordSchema(**record_dict)
            
            # If successful, dump model to dict (ensures data types are clean)
            valid_records.append(valid_user.model_dump())
            
        except ValidationError as e:
            # If failed, capture the error and the raw data
            quarantine_records.append({
                "raw_data": json.dumps(record_dict, default=str),
                "rejection_reason": str(e)
            })
        except Exception as e:
            # Catchall for other oddities
            quarantine_records.append({
                "raw_data": json.dumps(record_dict, default=str),
                "rejection_reason": f"Unexpected Error: {str(e)}"
            })

    # 3. Load into Database
    engine = create_engine(DB_CONNECTION_STRING)
    
    # Insert Valid Data
    if valid_records:
        df_valid = pd.DataFrame(valid_records)
        df_valid.to_sql('user_records', engine, if_exists='append', index=False)
    
    # Insert Quarantine Data
    if quarantine_records:
        df_quarantine = pd.DataFrame(quarantine_records)
        df_quarantine.to_sql('quarantine_records', engine, if_exists='append', index=False)

    # 4. Generate Data Quality Report
    valid_count = len(valid_records)
    quarantine_count = len(quarantine_records)
    corruption_rate = (quarantine_count / total_records) * 100

    print("\n====== DATA QUALITY REPORT ======")
    print(f"Total Records Processed: {total_records}")
    print(f"Successfully Ingested:   {valid_count}")
    print(f"Quarantined Records:     {quarantine_count}")
    print(f"Corruption Rate:         {corruption_rate:.2f}%")
    
    if quarantine_count > 0:
        print("\nTop Rejection Reasons:")
        # Simple analysis of rejection reasons
        reasons = pd.Series([r['rejection_reason'].split('\n')[0] for r in quarantine_records])
        print(reasons.value_counts().head(3))
    print("=================================\n")

if __name__ == "__main__":
    # Ensure SQL tables exist (for SQLite/Test)
    # In production, this would be a separate migration script
    engine = create_engine(DB_CONNECTION_STRING)
    with engine.connect() as conn:
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS user_records (
                id INTEGER PRIMARY KEY, full_name TEXT, email TEXT, age INTEGER, city TEXT, signup_date DATE
            )
        """))
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS quarantine_records (
                raw_data TEXT, rejection_reason TEXT, ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """))

    process_data('data/raw_data.csv')
