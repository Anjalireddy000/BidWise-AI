
from fastapi import FastAPI
from app.routes import upload, analysis

app = FastAPI(
    title="Bitwise AI - Proposal & RFP Agent",
    description="AI-powered RFP analysis and proposal generation platform",
    version="1.0.0"
)

# RFP Upload API
app.include_router(
    upload.router,
    prefix="/api",
    tags=["RFP Upload"]
)

# RFP Analysis API
app.include_router(
    analysis.router,
    prefix="/api",
    tags=["RFP Analysis"]
)

@app.get("/")
def home():
    return {
        "project": "Bitwise AI",
        "message": "Proposal & RFP Agent Backend is running!"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Bitwise AI Backend"
    }
