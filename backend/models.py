from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from .database import Base

class APIKey(Base):
    __tablename__ = "api_keys"

    id = Column(Integer, primary_key=True, index=True)
    key = Column(String, unique=True, index=True)
    owner = Column(String)
    tier = Column(String, default="free") # 'free' or 'premium'
    limit = Column(Integer, default=5)  # Requests per minute
    created_at = Column(DateTime, default=datetime.now)

class UsageLog(Base):
    __tablename__ = "usage_logs"

    id = Column(Integer, primary_key=True, index=True)
    api_key = Column(String, index=True)
    endpoint = Column(String)
    status_code = Column(Integer)
    timestamp = Column(DateTime, default=datetime.now)
