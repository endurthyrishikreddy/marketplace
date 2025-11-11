from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..db import VendorSessionLocal
from .. import schemas, crud, models, security
from .auth import require_role

router = APIRouter(prefix="/vendors", tags=["vendors"])


def get_vendor_db():
    db = VendorSessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/register")
def register_vendor(payload: schemas.VendorCreate, db: Session = Depends(get_vendor_db)):
    existing = crud.get_vendor_by_email(db, payload.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered as vendor")
    hashed = security.get_password_hash(payload.password)
    vendor = crud.create_vendor(db, email=payload.email, hashed_password=hashed, business_name=payload.business_name)
    return {"id": vendor.id, "email": vendor.email, "business_name": vendor.business_name}


@router.get("/me")
def me(current=Depends(require_role("vendor"))):
    return current.get("user")


@router.put("/me")
def update_me(payload: dict, current=Depends(require_role("vendor")), db: Session = Depends(get_vendor_db)):
    v = current.get("user")
    if payload.get("business_name"):
        v.business_name = payload.get("business_name")
    db.add(v)
    db.commit()
    db.refresh(v)
    return v


@router.post("/me/logo")
def upload_logo(current=Depends(require_role("vendor"))):
    return {"detail": "Logo upload not implemented in demo"}


@router.get("/me/products")
def my_products(current=Depends(require_role("vendor"))):
    return {"detail": "Products not implemented in demo"}


@router.get("/me/orders")
def my_orders(current=Depends(require_role("vendor"))):
    return {"detail": "Vendor orders not implemented in demo"}


@router.put("/me/orders/{order_id}/status")
def update_order_status(order_id: int, payload: dict, current=Depends(require_role("vendor"))):
    return {"detail": "Not implemented"}


@router.get("/me/analytics")
def analytics(current=Depends(require_role("vendor"))):
    v = current.get("user")
    # demo analytics from vendor model fields
    return {"vendor_id": v.id, "is_approved": v.is_approved}


@router.get("/{vendor_id}")
def public_profile(vendor_id: int, db: Session = Depends(get_vendor_db)):
    v = db.query(models.Vendor).get(vendor_id)
    if not v:
        raise HTTPException(status_code=404, detail="Vendor not found")
    return {"id": v.id, "business_name": v.business_name, "is_approved": v.is_approved}
