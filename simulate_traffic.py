import requests
import time
import random

BASE_URL = "http://localhost:8000"

def simulate_traffic():
    print("Simulating Traffic...")
    
    # 1. Create Keys
    print("Creating Keys...")
    res_free = requests.post(f"{BASE_URL}/generate-key", params={"owner": "free_user", "tier": "free"})
    print(f"Free Key Response: {res_free.text}")
    free_key = res_free.json()['api_key']

    res_premium = requests.post(f"{BASE_URL}/generate-key", params={"owner": "premium_user", "tier": "premium"})
    print(f"Premium Key Response: {res_premium.text}")
    premium_key = res_premium.json()['api_key']
    
    print(f"Free Key: {free_key}")
    print(f"Premium Key: {premium_key}")
    
    # 2. Generate Random Traffic
    print("\nGenerating Requests...")
    for i in range(20):
        # Pick a key randomly, bias towards premium sometimes
        key = free_key if random.random() < 0.5 else premium_key
        try:
            res = requests.get(f"{BASE_URL}/api/data", headers={"X-API-KEY": key})
            print(f"Request {i+1}: {res.status_code} (Key: {key[:5]}...)")
        except:
            pass
        time.sleep(0.2)

if __name__ == "__main__":
    simulate_traffic()
