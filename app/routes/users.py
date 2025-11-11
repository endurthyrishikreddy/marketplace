from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..db import UserSessionLocal
from .. import schemas, crud, models
from .auth import require_role

router = APIRouter(prefix="/users", tags=["users"])


def get_user_db():
    db = UserSessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/me", response_model=schemas.UserOut)
def read_me(current=Depends(require_role("customer")), db: Session = Depends(get_user_db)):
    user = current.get("user")
    return user


@router.put("/me", response_model=schemas.UserOut)
def update_me(payload: schemas.UserCreate, current=Depends(require_role("customer")), db: Session = Depends(get_user_db)):
    user = current.get("user")
    # simple update: only full_name and password
    if payload.full_name:
        user.full_name = payload.full_name
    if payload.password:
        from ..security import get_password_hash
        user.hashed_password = get_password_hash(payload.password)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.get("/me/orders")
def my_orders(current=Depends(require_role("customer"))):
    # Not implemented full orders model yet
    return {"detail": "Orders not implemented in demo"}


@router.get("/me/reviews")
def my_reviews(current=Depends(require_role("customer"))):
    return {"detail": "Reviews not implemented in demo"}


@router.get("/me/addresses")
def get_addresses(current=Depends(require_role("customer")), db: Session = Depends(get_user_db)):
    user = current.get("user")
    addrs = crud.get_addresses_for_user(db, user.id)
    return addrs


@router.post("/me/addresses")
def add_address(payload: dict, current=Depends(require_role("customer")), db: Session = Depends(get_user_db)):
    user = current.get("user")
    a = crud.create_address(db, user_id=user.id, label=payload.get("label"), line1=payload.get("line1"), city=payload.get("city"), state=payload.get("state"), country=payload.get("country"), zip_code=payload.get("zip_code"))
    return a


@router.delete("/me/addresses/{address_id}")
def remove_address(address_id: int, current=Depends(require_role("customer")), db: Session = Depends(get_user_db)):
    user = current.get("user")
    a = crud.delete_address(db, address_id=address_id, user_id=user.id)
    if not a:
        raise HTTPException(status_code=404, detail="Address not found")
    return {"deleted": address_id}
