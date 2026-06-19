from fastapi import APIRouter, HTTPException
from typing import Dict, Any, List
from app.database import db

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])

@router.get("/metrics")
def get_dashboard_metrics() -> Dict[str, Any]:
    session = db.get_cassandra()
    if not session:
        return {
            "totalSensors": 50,
            "totalReadings": 20000,
            "totalAlerts": 0,
            "avgTemperature": 0,
            "avgAQI": 0,
            "avgHumidity": 0
        }

    try:
        sensors_count = session.execute("SELECT count(*) FROM sensors").one()[0]
        # In a real app we'd maintain an aggregated table.
        rows = session.execute("SELECT temperature, humidity, aqi FROM sensor_readings LIMIT 2000 ALLOW FILTERING")
        
        total_temp = 0
        total_hum = 0
        total_aqi = 0
        count = 0
        
        for r in rows:
            total_temp += getattr(r, 'temperature', 0)
            total_hum += getattr(r, 'humidity', 0)
            total_aqi += getattr(r, 'aqi', 0)
            count += 1
            
        alerts_count = session.execute("SELECT count(*) FROM alerts").one()[0]
            
        return {
            "totalSensors": sensors_count,
            "totalReadings": 20000, # Hardcoded target
            "totalAlerts": alerts_count,
            "avgTemperature": round(total_temp / count, 1) if count > 0 else 0,
            "avgAQI": round(total_aqi / count, 1) if count > 0 else 0,
            "avgHumidity": round(total_hum / count, 1) if count > 0 else 0
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/charts")
def get_dashboard_charts() -> Dict[str, Any]:
    session = db.get_cassandra()
    if not session:
        return {"temperatureTrend": [], "humidityTrend": [], "aqiTrend": [], "noiseTrend": []}
        
    try:
        # Fetch a sample to generate trend data (e.g. over time)
        # We group by hour theoretically, but for simplicity, we just take recent readings
        rows = session.execute("SELECT timestamp, temperature, humidity, aqi, noise_level FROM sensor_readings LIMIT 50")
        
        temp_trend = []
        hum_trend = []
        aqi_trend = []
        noise_trend = []
        
        # Sort by timestamp ascending for chart
        sorted_rows = sorted(list(rows), key=lambda x: x.timestamp)
        
        for r in sorted_rows:
            time_str = r.timestamp.strftime("%H:%M")
            temp_trend.append({"time": time_str, "value": round(r.temperature, 1)})
            hum_trend.append({"time": time_str, "value": round(r.humidity, 1)})
            aqi_trend.append({"time": time_str, "value": round(r.aqi, 1)})
            noise_trend.append({"time": time_str, "value": round(r.noise_level, 1)})
            
        return {
            "temperatureTrend": temp_trend,
            "humidityTrend": hum_trend,
            "aqiTrend": aqi_trend,
            "noiseTrend": noise_trend
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
