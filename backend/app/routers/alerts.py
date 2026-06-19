from fastapi import APIRouter, HTTPException
from typing import List
from app.models import Alert
from app.database import db

router = APIRouter(prefix="/api/alerts", tags=["alerts"])

@router.get("/", response_model=List[Alert])
def get_alerts(severity: str = None, limit: int = 50):
    session = db.get_cassandra()
    if not session:
        # Fallback to mongo
        mongo = db.get_mongo()
        if mongo is not None:
            query = {"severity": severity} if severity else {}
            res = list(mongo.alerts.find(query, {"_id": 0}).sort("timestamp", -1).limit(limit))
            return res
        raise HTTPException(status_code=503, detail="Database connection not available")
        
    try:
        if severity:
            rows = session.execute(
                "SELECT * FROM alerts WHERE severity=%s LIMIT %s", 
                (severity, limit)
            )
        else:
            # We would need to query across all severities or use a materialized view.
            # Using ALLOW FILTERING for demo purposes
            rows = session.execute(f"SELECT * FROM alerts LIMIT {limit} ALLOW FILTERING")
            
        return [Alert(**row._asdict()) for row in rows]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
