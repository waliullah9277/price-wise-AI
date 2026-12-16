
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


from fastapi import Depends, HTTPException
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session
from app.database import get_db

from app.routers import auth, seller, admin

from pathlib import Path
from fastapi.staticfiles import StaticFiles

from app.routers import laptops, marketplace

from app.routers import ml

from app.routers import recommendations

from app.routers import bd_ml

app = FastAPI(
    title="PriceWise AI API",
    description="Smart Reconditioned Laptop Marketplace",
    version="0.1.0"
)

app.include_router(auth.router)
app.include_router(seller.router)
app.include_router(admin.router)

# Allow frontend to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["*"],
)


# Product image storage
UPLOAD_ROOT = (
    Path(__file__).resolve().parent.parent / "uploads"
)

UPLOAD_ROOT.mkdir(parents=True, exist_ok=True)

app.mount(
    "/uploads",
    StaticFiles(directory=str(UPLOAD_ROOT)),
    name="uploads"
)

# New marketplace routers
app.include_router(laptops.router)
app.include_router(marketplace.router)

app.include_router(ml.router)
app.include_router(recommendations.router)
app.include_router(bd_ml.router)


@app.get("/")
def home():
    return {
        "project": "PriceWise AI",
        "message": "Welcome to PriceWise AI Backend"
    }


@app.get("/api/v1/health")
def health_check():
    return {
        "status": "ok",
        "service": "PriceWise AI API",
        "version": "0.1.0"
    }






@app.get("/api/v1/db-check")
def check_database(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))

    tables = set(inspect(db.get_bind()).get_table_names())

    required = {"users", "shops", "laptop_listings"}

    if not required.issubset(tables):
        raise HTTPException(
            status_code=503,
            detail="Required tables missing"
        )

    return {
        "status": "connected",
        "database": "SQLite",
        "tables": sorted(required)
    }
