import requests
import time

BASE_URL = "http://localhost:8000"

def test_backend():
    print("Testing Backend...")
    
    # 1. Generate Key
    try:
        res = requests.post(f"{BASE_URL}/generate-key", params={"owner": "test_user"})
        print(f"Generate Key Status: {res.status_code}")
        if res.status_code != 200:
            print("Failed to generate key")
            return
        
        data = res.json()
        api_key = data['api_key']
        limit = data['limit']
        print(f"Generated Key: {api_key}, Limit: {limit}")
    except Exception as e:
        print(f"Backend not reachable: {e}")
        return

    # 2. Test Rate Limiting
    print(f"\nTesting Rate Limiting (Limit: {limit})...")
    for i in range(limit + 2):
        res = requests.get(f"{BASE_URL}/api/data", headers={"X-API-KEY": api_key})
        print(f"Request {i+1}: Status {res.status_code}")
        if res.status_code == 429:
            print("Rate Limit Exceeded as expected!")
            break
        time.sleep(0.1)
    else:
        print("Warning: Rate Limit NOT triggered.")

if __name__ == "__main__":
    test_backend()
