from fastapi import FastAPI
from .routes import auth, users, vendors, admin, web
from .db import init_db
from .models import UserBase, VendorBase, AdminBase
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Marketplace Auth Demo")

# mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(vendors.router)
app.include_router(admin.router)
app.include_router(web.router)


@app.on_event("startup")
def on_startup():
    # ensure DBs and tables exist
    init_db(UserBase, VendorBase, AdminBase)


@app.get("/health")
def health():
    return {"status": "ok"}
