from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from .. import schemas, security, crud, models
from ..db import UserSessionLocal, VendorSessionLocal, AdminSessionLocal, init_db
import os

router = APIRouter(prefix="/auth", tags=["auth"])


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


@router.post("/register", response_model=schemas.UserOut)
def register_user(payload: schemas.UserCreate, db: Session = Depends(get_user_db)):
    existing = crud.get_user_by_email(db, payload.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    hashed = security.get_password_hash(payload.password)
    user = crud.create_user(db, email=payload.email, hashed_password=hashed, full_name=payload.full_name)
    return user


@router.post("/vendor/register", response_model=schemas.UserOut)
def register_vendor(payload: schemas.VendorCreate, db: Session = Depends(get_vendor_db)):
    existing = crud.get_vendor_by_email(db, payload.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered as vendor")
    hashed = security.get_password_hash(payload.password)
    vendor = crud.create_vendor(db, email=payload.email, hashed_password=hashed, business_name=payload.business_name)
    # return a minimal representation
    return {"id": vendor.id, "email": vendor.email, "full_name": vendor.business_name}


@router.post("/admin/register", response_model=schemas.UserOut)
def register_admin(payload: schemas.AdminCreate, db: Session = Depends(get_admin_db)):
    # protect admin creation with ADMIN_CODE env var
    code = os.environ.get("ADMIN_CODE", "secret-admin-code")
    # payload must include the special code in password field (simple for demo)
    if payload.password != code:
        raise HTTPException(status_code=403, detail="Invalid admin creation code")
    # create admin user record with a generated password (not used)
    hashed = security.get_password_hash(code)
    admin = crud.create_admin(db, email=payload.email, hashed_password=hashed)
    return {"id": admin.id, "email": admin.email, "full_name": None}


@router.post("/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(),
          user_db: Session = Depends(get_user_db),
          vendor_db: Session = Depends(get_vendor_db),
          admin_db: Session = Depends(get_admin_db)):
    # Try user
    user = crud.get_user_by_email(user_db, form_data.username)
    role = None
    db_obj = None
    if user and security.verify_password(form_data.password, user.hashed_password):
        role = "customer"
        db_obj = user
    else:
        v = crud.get_vendor_by_email(vendor_db, form_data.username)
        if v and security.verify_password(form_data.password, v.hashed_password):
            role = "vendor"
            db_obj = v
        else:
            a = crud.get_admin_by_email(admin_db, form_data.username)
            if a and security.verify_password(form_data.password, a.hashed_password):
                role = "admin"
                db_obj = a

    if not role:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username or password")

    token = security.create_access_token({"sub": str(db_obj.id), "role": role})
    return {"access_token": token, "token_type": "bearer"}


from fastapi import Security, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_identity(request: Request, credentials: HTTPAuthorizationCredentials = Security(bearer_scheme),
                         user_db: Session = Depends(get_user_db),
                         vendor_db: Session = Depends(get_vendor_db),
                         admin_db: Session = Depends(get_admin_db)):
    token = None
    # Try Authorization header first
    if credentials:
        token = credentials.credentials
    # Fall back to cookie
    if not token:
        token = request.cookies.get("access_token")
    
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    try:
        payload = security.decode_token(token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    sub = payload.get("sub")
    role = payload.get("role")
    if role == "customer":
        u = user_db.query(models.User).get(int(sub))
        if not u:
            raise HTTPException(status_code=404, detail="User not found")
        return {"role": role, "user": u}
    if role == "vendor":
        v = vendor_db.query(models.Vendor).get(int(sub))
        if not v:
            raise HTTPException(status_code=404, detail="Vendor not found")
        return {"role": role, "user": v}
    if role == "admin":
        a = admin_db.query(models.Admin).get(int(sub))
        if not a:
            raise HTTPException(status_code=404, detail="Admin not found")
        return {"role": role, "user": a}
    raise HTTPException(status_code=400, detail="Unknown role")


def require_role(required: str):
    def _require(current=Depends(get_current_identity)):
        if current["role"] != required:
            raise HTTPException(status_code=403, detail="Operation forbidden for your role")
        return current
    return _require
