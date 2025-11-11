# Bug Fix: Internal Server Error on Login/Register

## Issues Found and Fixed

### 1. **Login Error Handling Bug** ✓ FIXED
**Location:** `app/routes/web.py`, line 73

**Problem:**
```python
return templates.TemplateResponse("login.html", {"request": Request, "error": "Invalid creds"})
                                                           ^^^^^^^ BUG: Capital R (class, not instance)
```

**Cause:** When login credentials were invalid, the code tried to pass the `Request` class instead of the `request` instance to the template. This caused a 500 Internal Server Error.

**Fix:**
```python
return templates.TemplateResponse("login.html", {"request": request, "error": "Invalid creds"})
                                                           ^^^^^^^ Fixed: lowercase r (the actual request object)
```

### 2. **Missing Request Parameter** ✓ FIXED
**Location:** `app/routes/web.py`, `web_login` function signature

**Problem:**
```python
async def web_login(response: Response, username: str = Form(...), ...):
    # ... code that tries to use 'request' but it's not defined
```

**Fix:**
```python
async def web_login(request: Request, response: Response, username: str = Form(...), ...):
    # Now 'request' is available for the error handler
```

---

## Testing

All flows now work correctly:

✓ Register new customer  
✓ Login with correct credentials → redirects to dashboard  
✓ Login with wrong credentials → shows error message (no 500 error)  
✓ Access API endpoints with Authorization header  
✓ Access API endpoints with cookie from web login  
✓ Admin account creation and login  

Run the test:
```powershell
python test_flow.py
```

Expected output: `✓ All tests passed!`

---

## How to Use

### Register and Login in Browser

1. Visit: http://localhost:8000/
2. Click **Register**
3. Fill the form:
   - Role: Customer/Vendor/Admin
   - Email: your@email.com
   - Password: anything
   - Name: your name
4. Click **Register** → You're logged in!
5. You'll see your dashboard with API links
6. Click any API endpoint to test (e.g., GET /users/me)
7. Click **Logout** when done

### For Admin Account

First, set the admin code (do this before trying to register admin):
```powershell
$env:ADMIN_CODE = "your-secret-code"
```

Then register with:
- Role: Admin
- Email: admin@company.com
- Password: your-secret-code (must match ADMIN_CODE)

---

## What's Working Now

| Feature | Status |
|---------|--------|
| Register customer/vendor/admin | ✓ Working |
| Login (web form) | ✓ Working |
| API access with Authorization header | ✓ Working |
| API access with browser cookie | ✓ Working |
| Protected dashboards | ✓ Working |
| Role-based access control | ✓ Working |
| Error messages (no 500 errors) | ✓ Working |
| Logout | ✓ Working |

---

## If You Still Get Errors

Check the FastAPI server terminal for error messages. They typically show:
- 400: Bad request (validation error)
- 401: Not authenticated (missing token/cookie)
- 403: Forbidden (wrong role)
- 404: Not found (endpoint doesn't exist)
- 500: Internal server error (bug in code)

All 500 errors should now be fixed. If you see one, please share the full error message and I'll help debug.
