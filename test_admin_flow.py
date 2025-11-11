#!/usr/bin/env python
"""Test admin flow: register admin → login → access dashboard"""
import requests
import sys
import time

BASE_URL = "http://localhost:8000"
ts = int(time.time())
admin_email = f"admin_{ts}@example.com"
# Use the admin code that matches the running server
ADMIN_CODE = "my-very-secret-admin-code"  # Change this to match your server's ADMIN_CODE

print("Admin Flow Test\n" + "="*50)

# 1. Register admin
print("\n1. Registering admin account...")
r = requests.post(f"{BASE_URL}/auth/admin/register", json={
    "email": admin_email,
    "password": ADMIN_CODE  # Must match server's ADMIN_CODE
})
if r.status_code != 200:
    print(f"   ✗ Failed: {r.status_code} {r.text}")
    sys.exit(1)
print(f"   ✓ Registered: {r.json()}")

# 2. Login as admin
print("\n2. Logging in as admin...")
r = requests.post(f"{BASE_URL}/auth/login", data={
    "username": admin_email,
    "password": ADMIN_CODE
})
if r.status_code != 200:
    print(f"   ✗ Failed: {r.status_code} {r.text}")
    sys.exit(1)
token = r.json().get("access_token")
print(f"   ✓ Got token: {token[:20]}...")

# 3. Access admin dashboard
print("\n3. Accessing admin dashboard...")
r = requests.get(f"{BASE_URL}/admin/dashboard", headers={
    "Authorization": f"Bearer {token}"
})
if r.status_code != 200:
    print(f"   ✗ Failed: {r.status_code} {r.text}")
    sys.exit(1)
stats = r.json()
print(f"   ✓ Got stats: users={stats['users']}, vendors={stats['vendors']}, pending={stats['pending_vendors']}")

# 4. Get all vendors
print("\n4. Getting all vendors...")
r = requests.get(f"{BASE_URL}/admin/vendors", headers={
    "Authorization": f"Bearer {token}"
})
if r.status_code != 200:
    print(f"   ✗ Failed: {r.status_code} {r.text}")
    sys.exit(1)
print(f"   ✓ Got {len(r.json())} vendors")

# 5. Web login as admin
print("\n5. Testing web login as admin...")
session = requests.Session()
r = session.post(f"{BASE_URL}/web/login", data={
    "username": admin_email,
    "password": "admin-test-123"
}, allow_redirects=False)
if r.status_code != 303:
    print(f"   ✗ Failed: expected 303, got {r.status_code}")
    sys.exit(1)
redirect_to = r.headers.get("location")
print(f"   ✓ Redirected to: {redirect_to}")

# 6. Access admin dashboard page with cookie
print("\n6. Accessing admin dashboard page with cookie...")
r = session.get(f"{BASE_URL}{redirect_to}")
if r.status_code != 200:
    print(f"   ✗ Failed: {r.status_code}")
    sys.exit(1)
if "Admin Dashboard" not in r.text:
    print(f"   ✗ Admin Dashboard not in page")
    sys.exit(1)
print(f"   ✓ Got admin dashboard page")

# 7. API call with cookie
print("\n7. Testing API call with cookie...")
r = session.get(f"{BASE_URL}/admin/dashboard")
if r.status_code != 200:
    print(f"   ✗ Failed: {r.status_code} {r.text}")
    sys.exit(1)
print(f"   ✓ API call with cookie works")

print("\n" + "="*50)
print("✓ All admin tests passed!")
