from fastapi import APIRouter, HTTPException
from typing import List
from app.models import ClusterNode
from app.database import db

router = APIRouter(prefix="/api/cluster", tags=["cluster"])

@router.get("/status", response_model=List[ClusterNode])
def get_cluster_status():
    session = db.get_cassandra()
    if not session:
        raise HTTPException(status_code=503, detail="Cassandra connection unavailable")
        
    nodes = []
    try:
        hosts = session.cluster.metadata.all_hosts()
        for host in hosts:
            nodes.append(ClusterNode(
                address=host.address,
                datacenter=host.datacenter or "Unknown",
                rack=host.rack or "Unknown",
                status="UP" if host.is_up else "DOWN",
                state=host.state if hasattr(host, 'state') else "NORMAL"
            ))
        return nodes
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
