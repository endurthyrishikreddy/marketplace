from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..db import VendorSessionLocal, UserSessionLocal, AdminSessionLocal
from .. import crud, models
from .auth import require_role

router = APIRouter(prefix="/admin", tags=["admin"])


def get_vendor_db():
    db = VendorSessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_user_db():
    db = UserSessionLocal()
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


@router.get("/dashboard")
def dashboard(current=Depends(require_role("admin")), user_db: Session = Depends(get_user_db), vendor_db: Session = Depends(get_vendor_db)):
    users_count = user_db.query(models.User).count()
    vendors_count = vendor_db.query(models.Vendor).count()
    pending_vendors = vendor_db.query(models.Vendor).filter(models.Vendor.is_approved == False).count()
    return {"users": users_count, "vendors": vendors_count, "pending_vendors": pending_vendors}


@router.get("/vendors")
def list_vendors(only_pending: bool | None = None, current=Depends(require_role("admin")), db: Session = Depends(get_vendor_db)):
    v = crud.list_vendors(db, only_pending=only_pending)
    return v


@router.put("/vendors/{vendor_id}/approve")
def approve_vendor(vendor_id: int, current=Depends(require_role("admin")), db: Session = Depends(get_vendor_db)):
    v = crud.approve_vendor(db, vendor_id=vendor_id)
    if not v:
        raise HTTPException(status_code=404, detail="Vendor not found")
    return {"approved": vendor_id}


@router.delete("/vendors/{vendor_id}")
def delete_vendor(vendor_id: int, current=Depends(require_role("admin")), db: Session = Depends(get_vendor_db)):
    v = crud.delete_vendor(db, vendor_id=vendor_id)
    if not v:
        raise HTTPException(status_code=404, detail="Vendor not found")
    return {"deleted": vendor_id}


@router.get("/reviews")
def reviews(current=Depends(require_role("admin"))):
    return {"detail": "Review moderation not implemented in demo"}


@router.put("/reviews/{review_id}/approve")
def approve_review(review_id: int, current=Depends(require_role("admin"))):
    return {"detail": "Not implemented"}


@router.delete("/reviews/{review_id}")
def delete_review(review_id: int, current=Depends(require_role("admin"))):
    return {"detail": "Not implemented"}


@router.get("/orders")
def list_orders(current=Depends(require_role("admin"))):
    return {"detail": "Orders not implemented in demo"}
