from fastapi import APIRouter, HTTPException
from typing import List
from app.models import SensorResponse, SensorCreate
from app.database import db

router = APIRouter(prefix="/api/sensors", tags=["sensors"])

@router.get("/", response_model=List[SensorResponse])
def get_sensors():
    session = db.get_cassandra()
    if not session:
        # Fallback to Mongo if Cassandra is down (for testing)
        mongo = db.get_mongo()
        if mongo is not None:
            return list(mongo.sensors.find({}, {"_id": 0}))
        raise HTTPException(status_code=503, detail="Database connection not available")

    rows = session.execute("SELECT * FROM sensors")
    return [SensorResponse(**row._asdict()) for row in rows]

@router.get("/{sensor_id}", response_model=SensorResponse)
def get_sensor(sensor_id: str):
    session = db.get_cassandra()
    if not session:
        raise HTTPException(status_code=503, detail="Database connection not available")

    row = session.execute("SELECT * FROM sensors WHERE sensor_id=%s", (sensor_id,)).one()
    if not row:
        raise HTTPException(status_code=404, detail="Sensor not found")
    return SensorResponse(**row._asdict())

@router.post("/", response_model=SensorResponse)
def create_sensor(sensor: SensorCreate):
    session = db.get_cassandra()
    if not session:
        raise HTTPException(status_code=503, detail="Database connection not available")

    session.execute(
        "INSERT INTO sensors (sensor_id, name, location, latitude, longitude, status) VALUES (%s, %s, %s, %s, %s, %s)",
        (sensor.sensor_id, sensor.name, sensor.location, sensor.latitude, sensor.longitude, sensor.status)
    )
    
    # Also mirror to mongo
    mongo = db.get_mongo()
    if mongo is not None:
        mongo_sensor = sensor.dict()
        mongo.sensors.insert_one(mongo_sensor)

    return sensor
