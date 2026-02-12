from sqlalchemy import create_engine, text
import pandas as pd
from datetime import datetime

# Use correct DB file
SQLALCHEMY_DATABASE_URL = "sqlite:///./backend/sql_app_v2.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL)

with engine.connect() as conn:
    result = conn.execute(text("SELECT timestamp FROM usage_logs ORDER BY id DESC LIMIT 1")).fetchone()
    if result:
        print(f"Latest Timestamp in DB: {result[0]}")
        print(f"Current System Time:    {datetime.now()}")
    else:
        print("No logs found.")
