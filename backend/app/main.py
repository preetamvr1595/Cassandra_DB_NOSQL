from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import db
from app.routers import sensors, readings, analytics, benchmark, alerts, consistency, cluster, reports

app = FastAPI(title="Smart City Monitoring System API - Enterprise Edition")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    db.connect()

app.include_router(sensors.router)
app.include_router(readings.router)
app.include_router(analytics.router)
app.include_router(benchmark.router)
app.include_router(alerts.router)
app.include_router(consistency.router)
app.include_router(cluster.router)
app.include_router(reports.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to Smart City Monitoring System API"}
