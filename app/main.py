from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import detect, monitor, mitigate, predictions

app = FastAPI(
    title="Urban Heat Monitoring API",
    description="AI-driven real-time thermal monitoring for Nigerian infrastructure",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(detect.router, prefix="/api/detect", tags=["Detection"])
app.include_router(monitor.router, prefix="/api/monitor", tags=["Monitoring"])
app.include_router(mitigate.router, prefix="/api/mitigate", tags=["Mitigation"])
app.include_router(predictions.router, prefix="/api/predictions", tags=["Predictions"])

@app.get("/")
def root():
    return {
        "message": "Urban Heat Monitoring System API",
        "version": "2.0.0",
        "status": "running",
        "database": "supabase"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}
