import pandas as pd
import random
import os
from faker import Faker

fake = Faker()

def generate_mock_data(filename='data/raw_data.csv', total_records=1000):
    print(f"Generating {total_records} records...")
    data = []
    
    for i in range(total_records):
        # 80% chance of a good record, 20% chance of a corrupted one
        if random.random() > 0.2:
            row = {
                "id": i + 1,
                "full_name": fake.name(),
                "email": fake.email(),
                "age": random.randint(18, 90),
                "city": fake.city(),
                "signup_date": fake.date_this_decade()
            }
        else:
            # Introduce errors
            error_type = random.choice(['bad_email', 'bad_age', 'missing_name'])
            row = {
                "id": i + 1,
                "full_name": "" if error_type == 'missing_name' else fake.name(),
                "email": "not-an-email" if error_type == 'bad_email' else fake.email(),
                "age": -5 if error_type == 'bad_age' else random.randint(18, 90),
                "city": fake.city(),
                "signup_date": fake.date_this_decade()
            }
        data.append(row)

    # Convert to DataFrame
    df = pd.DataFrame(data)
    
    # Debug: Check if dataframe is empty
    if df.empty:
        print("ERROR: No data was generated!")
        return

    # Ensure the directory exists
    os.makedirs(os.path.dirname(filename), exist_ok=True)

    # Save to CSV
    try:
        df.to_csv(filename, index=False)
        print(f"SUCCESS: Generated {len(df)} records in '{filename}'")
    except Exception as e:
        print(f"ERROR: Could not write to file. Reason: {e}")

if __name__ == "__main__":
    generate_mock_data()