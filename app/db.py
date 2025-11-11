from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Three separate local SQLite databases (one per role)
USER_DB_URL = "sqlite:///./users.db"
VENDOR_DB_URL = "sqlite:///./vendors.db"
ADMIN_DB_URL = "sqlite:///./admins.db"

user_engine = create_engine(USER_DB_URL, connect_args={"check_same_thread": False})
vendor_engine = create_engine(VENDOR_DB_URL, connect_args={"check_same_thread": False})
admin_engine = create_engine(ADMIN_DB_URL, connect_args={"check_same_thread": False})

UserSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=user_engine)
VendorSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=vendor_engine)
AdminSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=admin_engine)

def init_db(BaseUser, BaseVendor, BaseAdmin):
    # Create tables for each DB
    BaseUser.metadata.create_all(bind=user_engine)
    BaseVendor.metadata.create_all(bind=vendor_engine)
    BaseAdmin.metadata.create_all(bind=admin_engine)
