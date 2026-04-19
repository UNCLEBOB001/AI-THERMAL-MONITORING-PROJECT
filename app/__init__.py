from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import thermal, infrastructure, predictions, mitigation, alerts

app = FastAPI(
    title="Urban Heat Monitoring API",
    description="Real-time thermal monitoring for Nigerian infrastructure",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(thermal.router, prefix="/api/thermal", tags=["Thermal Data"])
app.include_router(infrastructure.router, prefix="/api/infrastructure", tags=["Infrastructure"])
app.include_router(predictions.router, prefix="/api/predictions", tags=["Predictions"])
app.include_router(mitigation.router, prefix="/api/mitigation", tags=["Mitigation"])
app.include_router(alerts.router, prefix="/api/alerts", tags=["Alerts"])

@app.get("/")
def root():
    return {"message": "Urban Heat Monitoring System API", "status": "running"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}