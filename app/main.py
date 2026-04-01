from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import IntegrityError
from .database import engine, Base
from .routers import users, records, dashboard
from . import auth, models

# Create DB tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Finance Data Processing and Access Control System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users.router)
app.include_router(records.router)
app.include_router(dashboard.router)


@app.post("/auth/token", response_model=auth.schemas.Token)
def login_for_access_token(username: str, db=Depends(auth.get_db)):
    user = db.query(models.User).filter(models.User.name == username).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User is inactive")

    for token, data in auth.fake_tokens.items():
        if data["username"] == username:
            return {"access_token": token, "token_type": "bearer"}

    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No token available for user")


@app.on_event("startup")
def startup_populate_admin():
    db = auth.SessionLocal()
    try:
        existing = db.query(models.User).filter(models.User.name == "admin").first()
        if not existing:
            admin_user = models.User(name="admin", role=models.UserRole.admin, is_active=True)
            analyst_user = models.User(name="analyst", role=models.UserRole.analyst, is_active=True)
            viewer_user = models.User(name="viewer", role=models.UserRole.viewer, is_active=True)
            db.add_all([admin_user, analyst_user, viewer_user])
            db.commit()
    except IntegrityError:
        db.rollback()
    finally:
        db.close()
