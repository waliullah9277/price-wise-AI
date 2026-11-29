
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="PriceWise AI API",
    description="Smart Reconditioned Laptop Marketplace",
    version="0.1.0"
)

# Allow frontend to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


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
