from fastapi import APIRouter, HTTPException
from typing import List
from app.models import ReadingResponse
from app.database import db

router = APIRouter(prefix="/api/readings", tags=["readings"])

@router.get("/", response_model=List[ReadingResponse])
def get_recent_readings(limit: int = 100):
    session = db.get_cassandra()
    if not session:
        # Fallback to Mongo
        mongo = db.get_mongo()
        if mongo is not None:
            # Note: naive find, real implementation needs sorting and limit
            res = list(mongo.readings.find({}, {"_id": 0}).limit(limit))
            return res
        raise HTTPException(status_code=503, detail="Database connection not available")

    # This requires ALLOW FILTERING if we don't query by partition key in Cassandra,
    # In a real scenario, we'd query by sensor_id or location. For demo, we might use a materialized view.
    # To keep it simple, if no sensor_id is provided, we might just query the location_readings table.
    try:
        rows = session.execute(f"SELECT * FROM sensor_readings LIMIT {limit} ALLOW FILTERING")
        return [ReadingResponse(**row._asdict()) for row in rows]
    except Exception as e:
         raise HTTPException(status_code=500, detail=str(e))

@router.get("/location/{location}", response_model=List[ReadingResponse])
def get_readings_by_location(location: str, limit: int = 100):
    session = db.get_cassandra()
    if not session:
        raise HTTPException(status_code=503, detail="Database connection not available")

    # Use the optimized location_readings table
    rows = session.execute(
        "SELECT * FROM location_readings WHERE location=%s LIMIT %s",
        (location, limit)
    )
    return [ReadingResponse(**row._asdict()) for row in rows]
