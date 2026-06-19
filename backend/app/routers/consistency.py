import time
import uuid
from datetime import datetime
from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from cassandra import ConsistencyLevel
from cassandra.query import SimpleStatement
from app.database import db

router = APIRouter(prefix="/api/consistency", tags=["consistency"])

@router.post("/test")
def run_consistency_test() -> Dict[str, str]:
    session = db.get_cassandra()
    if not session:
        raise HTTPException(status_code=503, detail="Cassandra is required for this test.")

    levels = [
        ("ONE", ConsistencyLevel.ONE),
        ("QUORUM", ConsistencyLevel.QUORUM),
        ("ALL", ConsistencyLevel.ALL)
    ]
    
    test_id = uuid.uuid4()
    
    for name, level in levels:
        try:
            write_stmt = SimpleStatement(
                """INSERT INTO location_readings (location, timestamp, temperature) 
                   VALUES (%s, %s, %s)""",
                consistency_level=level
            )
            
            t0 = time.time()
            for _ in range(5):
                session.execute(write_stmt, ("ConsTest", datetime.now(), 25.0))
            write_latency = ((time.time() - t0) / 5) * 1000 # ms
            
            read_stmt = SimpleStatement(
                "SELECT * FROM location_readings WHERE location='ConsTest' LIMIT 1",
                consistency_level=level
            )
            t0 = time.time()
            for _ in range(5):
                session.execute(read_stmt)
            read_latency = ((time.time() - t0) / 5) * 1000 # ms
            
            # Save
            save_stmt = SimpleStatement(
                "INSERT INTO consistency_metrics (test_id, consistency_level, read_latency, write_latency, timestamp) VALUES (%s, %s, %s, %s, %s)",
                consistency_level=ConsistencyLevel.ONE
            )
            session.execute(save_stmt, (test_id, name, read_latency, write_latency, datetime.now()))
            
        except Exception as e:
            # Save failure with -1 latency
            save_stmt = SimpleStatement(
                "INSERT INTO consistency_metrics (test_id, consistency_level, read_latency, write_latency, timestamp) VALUES (%s, %s, %s, %s, %s)",
                consistency_level=ConsistencyLevel.ONE
            )
            session.execute(save_stmt, (test_id, name, -1.0, -1.0, datetime.now()))
            
    return {"status": "success", "message": "Consistency tests completed."}

@router.get("/results")
def get_consistency_results() -> List[Dict[str, Any]]:
    session = db.get_cassandra()
    if not session:
        return []
        
    try:
        # Get all, we will return the latest for each level
        rows = session.execute("SELECT consistency_level, read_latency, write_latency, timestamp FROM consistency_metrics")
        
        # Group by level, keep latest
        latest_metrics = {}
        for row in rows:
            level = row.consistency_level
            if level not in latest_metrics or row.timestamp > latest_metrics[level]['timestamp']:
                latest_metrics[level] = {
                    "consistency_level": level,
                    "read_latency_ms": row.read_latency,
                    "write_latency_ms": row.write_latency,
                    "timestamp": row.timestamp
                }
                
        results = []
        for level in ['ONE', 'QUORUM', 'ALL']:
            if level in latest_metrics:
                m = latest_metrics[level]
                success = m['read_latency_ms'] >= 0 and m['write_latency_ms'] >= 0
                results.append({
                    "consistencyLevel": level,
                    "readLatency": round(m['read_latency_ms'], 2) if success else 0,
                    "writeLatency": round(m['write_latency_ms'], 2) if success else 0,
                    "availability": "100%" if success else "Unavailable"
                })
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

