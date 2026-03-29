# test.py - Test all APIs
import requests
import time

BASE = "http://localhost:5000"

def test():
    print("\n=== TESTING APIS ===\n")
    
    # 1. Test ping
    print("1. Testing ping...")
    r = requests.get(f"{BASE}/ping")
    print(f"   Result: {r.json()}")
    
    # 2. Test register
    print("\n2. Testing register...")
    r = requests.post(f"{BASE}/reg", json={
        "name": "john",
        "email": "john@test.com", 
        "pwd": "pass123"
    })
    print(f"   Result: {r.json()}")
    
    # 3. Test login
    print("\n3. Testing login...")
    r = requests.post(f"{BASE}/login", json={
        "name": "john",
        "pwd": "pass123"
    })
    data = r.json()
    print(f"   Result: {data}")
    token = data.get("token")
    
    if not token:
        print("   FAILED: No token")
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # 4. Test upload
    print("\n4. Testing upload...")
    files = {"file": ("test.txt", "Hello World", "text/plain")}
    r = requests.post(f"{BASE}/up", headers=headers, files=files)
    print(f"   Result: {r.json()}")
    fid = r.json().get("fid")
    
    # 5. Test get files
    print("\n5. Testing get files...")
    r = requests.get(f"{BASE}/files", headers=headers)
    print(f"   Result: {r.json()}")
    
    # 6. Test share
    print("\n6. Testing share...")
    r = requests.post(f"{BASE}/share", headers=headers, json={
        "fid": fid,
        "target": "john"
    })
    print(f"   Result: {r.json()}")
    
    print("\n=== ALL TESTS COMPLETE ===\n")

if __name__ == "__main__":
    test()