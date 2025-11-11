from . import models
from .db import UserSessionLocal, VendorSessionLocal, AdminSessionLocal
from sqlalchemy.orm import Session


def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()


def create_user(db: Session, *, email: str, hashed_password: str, full_name: str | None = None):
    user = models.User(email=email, hashed_password=hashed_password, full_name=full_name)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_addresses_for_user(db: Session, user_id: int):
    return db.query(models.Address).filter(models.Address.user_id == user_id).all()


def create_address(db: Session, user_id: int, label: str | None, line1: str, city: str | None, state: str | None, country: str | None, zip_code: str | None):
    a = models.Address(user_id=user_id, label=label, line1=line1, city=city, state=state, country=country, zip_code=zip_code)
    db.add(a)
    db.commit()
    db.refresh(a)
    return a


def delete_address(db: Session, address_id: int, user_id: int):
    a = db.query(models.Address).filter(models.Address.id == address_id, models.Address.user_id == user_id).first()
    if not a:
        return None
    db.delete(a)
    db.commit()
    return a


def get_vendor_by_email(db: Session, email: str):
    return db.query(models.Vendor).filter(models.Vendor.email == email).first()


def create_vendor(db: Session, *, email: str, hashed_password: str, business_name: str | None = None):
    v = models.Vendor(email=email, hashed_password=hashed_password, business_name=business_name)
    db.add(v)
    db.commit()
    db.refresh(v)
    return v


def list_vendors(db: Session, only_pending: bool | None = None):
    q = db.query(models.Vendor)
    if only_pending is True:
        q = q.filter(models.Vendor.is_approved == False)
    if only_pending is False:
        q = q.filter(models.Vendor.is_approved == True)
    return q.all()


def approve_vendor(db: Session, vendor_id: int):
    v = db.query(models.Vendor).get(vendor_id)
    if not v:
        return None
    v.is_approved = True
    db.add(v)
    db.commit()
    db.refresh(v)
    return v


def delete_vendor(db: Session, vendor_id: int):
    v = db.query(models.Vendor).get(vendor_id)
    if not v:
        return None
    db.delete(v)
    db.commit()
    return v


def get_admin_by_email(db: Session, email: str):
    return db.query(models.Admin).filter(models.Admin.email == email).first()


def create_admin(db: Session, *, email: str, hashed_password: str):
    a = models.Admin(email=email, hashed_password=hashed_password)
    db.add(a)
    db.commit()
    db.refresh(a)
    return a
