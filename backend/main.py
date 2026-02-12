from fastapi import FastAPI, Depends, HTTPException, Header, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import redis
import secrets
import time
from . import models, database

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI()

# Connect to Redis
# In a real app, use environment variables for host/port
class MockRedis:
    def __init__(self):
        self.data = {}
        self.expiries = {}
    
    def get(self, name):
        # Check expiry
        if name in self.expiries and self.expiries[name] < time.time():
            del self.data[name]
            del self.expiries[name]
            return None
        return self.data.get(name)
    
    def pipeline(self):
        return self
        
    def incr(self, name):
        val = int(self.get(name) or 0) + 1
        self.data[name] = str(val)
        return val
        
    def expire(self, name, time_sec):
        self.expiries[name] = time.time() + time_sec
        return True
        
    def execute(self):
        pass

try:
    r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)
    r.ping() # Check connection
    print("Connected to Redis")
except redis.ConnectionError:
    print("Could not connect to Redis. Using in-memory fallback.")
    r = MockRedis()

def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Middleware for Rate Limiting
@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    if request.url.path in ["/", "/docs", "/openapi.json", "/generate-key"]:
        return await call_next(request)



    api_key = request.headers.get("X-API-KEY")
    if not api_key:
        return JSONResponse(status_code=401, content={"detail": "Missing X-API-KEY header"})

    # Check if key exists in DB (optimally, cache valid keys in Redis to avoid DB hit every request)
    # For this hackathon scope, we'll check DB or a simple cache
    # But to use the limit from DB, we need to query it.
    
    # We can create a new session
    db = next(database.get_db())
    key_record = db.query(models.APIKey).filter(models.APIKey.key == api_key).first()
    db.close()

    # Create Usage Log
    try:
        usage_log = models.UsageLog(
            api_key=api_key, 
            endpoint=request.url.path, 
            status_code=200 # Placeholder, will update if 429
        )
        db.add(usage_log)
        db.commit()
    except:
        pass

    if not key_record:
         return JSONResponse(status_code=403, content={"detail": "Invalid API Key"})
    
    # Rate Limiting Logic
    # Key: rate_limit:{api_key}
    # Window: 1 minute (60 seconds)
    
    key = f"rate_limit:{api_key}"
    count = r.get(key)
    
    if count and int(count) >= key_record.limit:
        # Update log to 429
        try:
            usage_log.status_code = 429
            db.commit()
        except:
             pass
        return JSONResponse(status_code=429, content={"detail": "Rate limit exceeded"})
        
    pipe = r.pipeline()
    pipe.incr(key)
    if not count:
         pipe.expire(key, 60) # Set expiry for 1 minute window on first request
    pipe.execute()
    
    response = await call_next(request)
    return response

@app.post("/generate-key")
def generate_key(owner: str = "user", tier: str = "free", db: Session = Depends(get_db)):
    new_key = secrets.token_hex(16)
    limit = 60 if tier == "premium" else 5
    db_key = models.APIKey(key=new_key, owner=owner, tier=tier, limit=limit)
    db.add(db_key)
    db.commit()
    db.refresh(db_key)
    return {"api_key": new_key, "limit": db_key.limit, "owner": owner, "tier": tier}

@app.get("/api/data")
def get_data(x_api_key: str = Header(None)):
    return {"data": "This is protected data", "key_used": x_api_key}

@app.get("/api/usage")
def get_usage_stats(db: Session = Depends(get_db)):
    try:
        logs = db.query(models.UsageLog).all()
        return [
            {
                "timestamp": log.timestamp,
                "api_key": log.api_key,
                "status_code": log.status_code,
                "endpoint": log.endpoint
            }
            for log in logs
        ]
    except Exception as e:
        return []

@app.get("/")
def read_root():
    return {
        "message": "Welcome to Smart API Management System",
        "docs": "http://localhost:8000/docs",
        "generate_key_url": "http://localhost:8000/generate-key",
        "frontend_dashboard": "http://localhost:8501"
    }

@app.delete("/admin/reset")
def reset_system(db: Session = Depends(get_db)):
    # Clear DB tables
    db.query(models.UsageLog).delete()
    db.query(models.APIKey).delete()
    db.commit()
    
    # Clear In-Memory Redis
    global r
    if isinstance(r, MockRedis):
        r.data = {}
        r.expiries = {}
    elif hasattr(r, 'flushdb'):
        try:
             r.flushdb()
        except:
             pass
             
    return {"message": "System Reset Successful. All keys and logs deleted."}
