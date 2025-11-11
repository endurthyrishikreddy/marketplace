from fastapi import APIRouter, Request, Form, Depends, Response, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from starlette.status import HTTP_303_SEE_OTHER
from ..security import create_access_token, decode_token
from ..crud import get_user_by_email, get_vendor_by_email, get_admin_by_email
from ..db import UserSessionLocal, VendorSessionLocal, AdminSessionLocal
from .. import models

router = APIRouter()
templates = Jinja2Templates(directory="templates")

# mount static is done in main


def get_user_db():
    db = UserSessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_vendor_db():
    db = VendorSessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_admin_db():
    db = AdminSessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@router.get("/login", response_class=HTMLResponse)
def login_get(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@router.post("/web/login")
async def web_login(request: Request, response: Response, username: str = Form(...), password: str = Form(...), user_db=Depends(get_user_db), vendor_db=Depends(get_vendor_db), admin_db=Depends(get_admin_db)):
    # Try user
    u = get_user_by_email(user_db, username)
    from ..security import verify_password
    role = None
    user_obj = None
    if u and verify_password(password, u.hashed_password):
        role = "customer"
        user_obj = u
    else:
        v = get_vendor_by_email(vendor_db, username)
        if v and verify_password(password, v.hashed_password):
            role = "vendor"
            user_obj = v
        else:
            a = get_admin_by_email(admin_db, username)
            if a and verify_password(password, a.hashed_password):
                role = "admin"
                user_obj = a

    if not role:
        return templates.TemplateResponse("login.html", {"request": request, "error": "Invalid creds"})

    token = create_access_token({"sub": str(user_obj.id), "role": role})
    # set cookie
    resp = RedirectResponse(url=f"/{role}/dashboard" if role != "customer" else "/user/dashboard", status_code=HTTP_303_SEE_OTHER)
    resp.set_cookie(key="access_token", value=token, httponly=True, samesite="lax")
    return resp


@router.get("/register", response_class=HTMLResponse)
def register_get(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})


@router.post("/web/register")
async def web_register(request: Request, role: str = Form(...), email: str = Form(...), password: str = Form(...), name: str = Form(None), user_db=Depends(get_user_db), vendor_db=Depends(get_vendor_db), admin_db=Depends(get_admin_db)):
    # Use existing crud functions by importing crud.create_*
    from ..security import get_password_hash
    from ..crud import create_user, create_vendor, create_admin

    try:
        if role == "customer":
            hashed = get_password_hash(password)
            u = create_user(user_db, email=email, hashed_password=hashed, full_name=name)
            token = create_access_token({"sub": str(u.id), "role": "customer"})
            resp = RedirectResponse(url="/user/dashboard", status_code=HTTP_303_SEE_OTHER)
            resp.set_cookie("access_token", token, httponly=True, samesite="lax")
            return resp
        if role == "vendor":
            hashed = get_password_hash(password)
            v = create_vendor(vendor_db, email=email, hashed_password=hashed, business_name=name)
            token = create_access_token({"sub": str(v.id), "role": "vendor"})
            resp = RedirectResponse(url="/vendor/dashboard", status_code=HTTP_303_SEE_OTHER)
            resp.set_cookie("access_token", token, httponly=True, samesite="lax")
            return resp
        if role == "admin":
            # Admin creation protected by env — reuse earlier logic: password must equal ADMIN_CODE
            import os
            code = os.environ.get("ADMIN_CODE", "secret-admin-code")
            if password != code:
                return templates.TemplateResponse("register.html", {"request": request, "error": "Invalid admin code"})
            hashed = get_password_hash(password)
            a = create_admin(admin_db, email=email, hashed_password=hashed)
            token = create_access_token({"sub": str(a.id), "role": "admin"})
            resp = RedirectResponse(url="/admin/dashboard", status_code=HTTP_303_SEE_OTHER)
            resp.set_cookie("access_token", token, httponly=True, samesite="lax")
            return resp
    except Exception as e:
        return templates.TemplateResponse("register.html", {"request": request, "error": str(e)})


def get_current_from_cookie(request: Request, user_db=Depends(get_user_db), vendor_db=Depends(get_vendor_db), admin_db=Depends(get_admin_db)):
    token = request.cookies.get("access_token")
    if not token:
        return None
    try:
        payload = decode_token(token)
    except Exception:
        return None
    sub = payload.get("sub")
    role = payload.get("role")
    if role == "customer":
        return {"role": role, "user": user_db.query(models.User).get(int(sub))}
    if role == "vendor":
        return {"role": role, "user": vendor_db.query(models.Vendor).get(int(sub))}
    if role == "admin":
        return {"role": role, "user": admin_db.query(models.Admin).get(int(sub))}
    return None


@router.get("/user/dashboard", response_class=HTMLResponse)
def user_dashboard(request: Request, current=Depends(get_current_from_cookie)):
    if not current or current.get("role") != "customer":
        return RedirectResponse(url="/login", status_code=HTTP_303_SEE_OTHER)
    return templates.TemplateResponse("dashboard_user.html", {"request": request, "user": current.get("user")})


@router.get("/vendor/dashboard", response_class=HTMLResponse)
def vendor_dashboard(request: Request, current=Depends(get_current_from_cookie)):
    if not current or current.get("role") != "vendor":
        return RedirectResponse(url="/login", status_code=HTTP_303_SEE_OTHER)
    return templates.TemplateResponse("dashboard_vendor.html", {"request": request, "user": current.get("user")})


@router.get("/admin/dashboard", response_class=HTMLResponse)
def admin_dashboard(request: Request, current=Depends(get_current_from_cookie)):
    if not current or current.get("role") != "admin":
        return RedirectResponse(url="/login", status_code=HTTP_303_SEE_OTHER)
    return templates.TemplateResponse("dashboard_admin.html", {"request": request, "user": current.get("user")})


@router.get("/logout")
def logout():
    resp = RedirectResponse(url='/', status_code=HTTP_303_SEE_OTHER)
    resp.delete_cookie("access_token")
    return resp
