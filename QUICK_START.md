# Quick Start Guide - Marketplace Auth Demo

## Prerequisites

Make sure you have:
- Python 3.9+ installed
- Virtual environment created (`.venv`)
- Dependencies installed: `pip install -r requirements.txt`

---

## Step 1: Set Admin Code (Optional but Recommended)

```powershell
$env:ADMIN_CODE = "secret-admin-123"
```

This allows you to create an admin account. Without this, admin registration will fail.

---

## Step 2: Start the FastAPI Server

Terminal 1:
```powershell
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload
```

Expected output:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
```

---

## Step 3: Open Browser

Go to: **http://localhost:8000**

---

## Step 4: Test the Application

### Option A: Web UI (Click Through)

1. **Register**
   - Click "Register" link
   - Choose role (Customer, Vendor, or Admin)
   - Fill email, password, name
   - Click Register
   - ✓ You're logged in!

2. **See Dashboard**
   - Customer → User Dashboard with links to API endpoints
   - Vendor → Vendor Dashboard
   - Admin → Admin Dashboard

3. **Access API Endpoints**
   - Click any API link
   - Browser automatically sends cookie
   - See JSON response

4. **Logout**
   - Click "Logout" link
   - Cookie deleted, redirected to home

### Option B: Automated Test

Terminal 2:
```powershell
.\.venv\Scripts\Activate.ps1
python test_flow.py
```

Expected output:
```
1. Registering test customer...
   ✓ Registered: {...}
2. Logging in...
   ✓ Got token: eyJhbGc...
3. Testing API with Authorization header...
   ✓ Got user: {...}
4. Testing web login redirect...
   ✓ Redirected to: /user/dashboard
5. Testing protected page with cookie...
   ✓ Got user dashboard page
6. Testing API call with cookie (as browser would)...
   ✓ API call with cookie works: test_customer_...@example.com

✓ All tests passed!
```

---

## Available Endpoints

### Authentication
- `POST /auth/register` - Register customer (JSON)
- `POST /auth/vendor/register` - Register vendor (JSON)
- `POST /auth/admin/register` - Register admin (JSON)
- `POST /auth/login` - Login (JSON)
- `POST /web/login` - Login via form
- `GET /logout` - Logout

### Web Pages (Rendered HTML)
- `GET /` - Home page
- `GET /login` - Login form
- `GET /register` - Register form
- `GET /user/dashboard` - Customer dashboard (needs login)
- `GET /vendor/dashboard` - Vendor dashboard (needs login)
- `GET /admin/dashboard` - Admin dashboard (needs login)

### API Endpoints (Return JSON)

**User (Customer Role)**
- `GET /users/me` - Your profile
- `GET /users/me/addresses` - Your saved addresses
- `POST /users/me/addresses` - Add address
- `DELETE /users/me/addresses/{id}` - Delete address

**Vendor**
- `GET /vendors/me` - Your vendor profile
- `PUT /vendors/me` - Update profile
- `GET /vendors/me/analytics` - Your analytics
- `GET /vendors/{vendor_id}` - Public vendor profile

**Admin**
- `GET /admin/dashboard` - Platform stats
- `GET /admin/vendors` - List all vendors
- `PUT /admin/vendors/{id}/approve` - Approve vendor
- `DELETE /admin/vendors/{id}` - Delete vendor

---

## Authentication Methods

### Method 1: Authorization Header (for API clients)
```bash
curl -H "Authorization: Bearer TOKEN" http://localhost:8000/users/me
```

### Method 2: HTTP Cookie (for browser)
1. Login → browser saves cookie automatically
2. Click API links → cookie sent with request
3. All requests authenticated ✓

---

## Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| "Internal Server Error (500)" | Check server logs; should be fixed now |
| "Email already registered" | Use a different email or unique one (e.g., test_123@example.com) |
| "Invalid creds" | Check email/password spelling |
| "Invalid admin code" | Set `$env:ADMIN_CODE` before registering admin |
| "Not authenticated" | Make sure you're logged in or have Authorization header |
| "Operation forbidden for your role" | You don't have permission for that endpoint (wrong role) |

---

## Example: Test Flow Manually

### Terminal 1 - Start Server
```powershell
uvicorn app.main:app --reload
```

### Terminal 2 - Create Customer via API
```powershell
$body = @{
    email = "alice@example.com"
    password = "Test123!"
    full_name = "Alice"
} | ConvertTo-Json

curl -Method POST -Uri "http://localhost:8000/auth/register" `
  -ContentType "application/json" -Body $body
```

Response:
```json
{"id":1,"email":"alice@example.com","full_name":"Alice"}
```

### Login via API
```powershell
curl -Method POST -Uri "http://localhost:8000/auth/login" `
  -Body "username=alice@example.com&password=Test123!" `
  -ContentType "application/x-www-form-urlencoded"
```

Response:
```json
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...","token_type":"bearer"}
```

### Use Token to Access Protected Endpoint
```powershell
$token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
curl -Method GET -Uri "http://localhost:8000/users/me" `
  -Headers @{"Authorization"="Bearer $token"}
```

Response:
```json
{"id":1,"email":"alice@example.com","full_name":"Alice","is_active":true,"is_verified":false,"role":"customer","created_at":"2024-01-15T..."}
```

---

## Project Structure

```
marketplace/
├── app/
│   ├── main.py           # FastAPI app entry point
│   ├── db.py             # Database connections (3 separate SQLite files)
│   ├── models.py         # ORM models (User, Vendor, Admin, Address)
│   ├── schemas.py        # Pydantic request/response schemas
│   ├── security.py       # Password hashing, JWT tokens
│   ├── crud.py           # Create/Read/Update/Delete helpers
│   └── routes/
│       ├── auth.py       # Authentication endpoints
│       ├── users.py      # User endpoints
│       ├── vendors.py    # Vendor endpoints
│       ├── admin.py      # Admin endpoints
│       └── web.py        # Web pages (HTML rendering)
├── templates/            # Jinja2 HTML templates
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard_user.html
│   ├── dashboard_vendor.html
│   └── dashboard_admin.html
├── static/               # Static assets
│   └── style.css
├── databases (created automatically):
│   ├── users.db          # Customer accounts
│   ├── vendors.db        # Vendor accounts
│   └── admins.db         # Admin accounts
├── requirements.txt      # Python dependencies
├── test_flow.py          # Automated test script
└── README.md
```

---

## Key Features

✓ **Separate DBs per Role** - Users, vendors, admins in separate SQLite files  
✓ **JWT Authentication** - Secure token-based auth  
✓ **Role-Based Access Control** - Different permissions for each role  
✓ **Web UI** - HTML pages with Jinja2 templates  
✓ **API Endpoints** - JSON API for programmatic access  
✓ **Cookie & Header Auth** - Works with both browsers and API clients  
✓ **Form Handling** - Register/login via web forms  
✓ **Protected Routes** - Dashboards require login  
✓ **Error Handling** - Proper error messages (no 500 errors)  

---

## Next Steps (Optional)

Want to expand this?

1. **Add Products & Orders** - Implement full e-commerce
2. **Add Reviews & Ratings** - Product feedback system
3. **Add Payments** - Stripe integration
4. **Deploy** - Docker + cloud hosting
5. **Frontend** - React SPA for better UX

Let me know what you'd like to add!
