#!/usr/bin/env python
"""Quick smoke test: register → login → api call with cookie"""
import requests
import sys
import time

BASE_URL = "http://localhost:8000"

# Use timestamp for unique email
ts = int(time.time())
email = f"test_customer_{ts}@example.com"

# 1. Register a test customer
print("1. Registering test customer...")
r = requests.post(f"{BASE_URL}/auth/register", json={
    "email": email,
    "password": "Test123!",
    "full_name": "Test Customer"
})
if r.status_code != 200:
    print(f"   ✗ Failed: {r.status_code} {r.text}")
    sys.exit(1)
print(f"   ✓ Registered: {r.json()}")

# 2. Login
print("\n2. Logging in...")
r = requests.post(f"{BASE_URL}/auth/login", data={
    "username": email,
    "password": "Test123!"
})
if r.status_code != 200:
    print(f"   ✗ Failed: {r.status_code} {r.text}")
    sys.exit(1)
token = r.json().get("access_token")
print(f"   ✓ Got token: {token[:20]}...")

# 3. Call protected API endpoint with Authorization header
print("\n3. Testing API with Authorization header...")
r = requests.get(f"{BASE_URL}/users/me", headers={
    "Authorization": f"Bearer {token}"
})
if r.status_code != 200:
    print(f"   ✗ Failed: {r.status_code} {r.text}")
    sys.exit(1)
print(f"   ✓ Got user: {r.json()}")

# 4. Test login redirect
print("\n4. Testing web login redirect...")
# Create session and login via web form
session = requests.Session()
r = session.post(f"{BASE_URL}/web/login", data={
    "username": email,
    "password": "Test123!"
}, allow_redirects=False)
if r.status_code != 303:
    print(f"   ✗ Failed: expected 303, got {r.status_code}")
    sys.exit(1)
redirect_to = r.headers.get("location")
print(f"   ✓ Redirected to: {redirect_to}")

# 5. Access protected page with cookie
print("\n5. Testing protected page with cookie...")
r = session.get(f"{BASE_URL}{redirect_to}")
if r.status_code != 200 or "User Dashboard" not in r.text:
    print(f"   ✗ Failed: {r.status_code}")
    sys.exit(1)
print(f"   ✓ Got user dashboard page")

# 6. Call protected API endpoint with cookie (set by browser)
print("\n6. Testing API call with cookie (as browser would)...")
r = session.get(f"{BASE_URL}/users/me")
if r.status_code != 200:
    print(f"   ✗ Failed: {r.status_code} {r.text}")
    sys.exit(1)
print(f"   ✓ API call with cookie works: {r.json()['email']}")

print("\n✓ All tests passed!")
