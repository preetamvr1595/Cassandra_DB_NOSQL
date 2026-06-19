from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from uuid import UUID

class SensorBase(BaseModel):
    name: str
    location: str
    latitude: float
    longitude: float
    status: str

class SensorCreate(SensorBase):
    sensor_id: str

class SensorResponse(SensorBase):
    sensor_id: str

class ReadingBase(BaseModel):
    sensor_id: str
    temperature: float
    humidity: float
    aqi: int
    noise_level: float
    location: str

class ReadingResponse(ReadingBase):
    reading_id: UUID
    timestamp: datetime

class Alert(BaseModel):
    alert_id: UUID
    sensor_id: str
    location: str
    timestamp: datetime
    alert_type: str  # e.g., Temperature, AQI
    severity: str    # Critical, Medium, Low
    value: float

class DashboardMetrics(BaseModel):
    total_sensors: int
    total_readings: int
    active_alerts: int
    avg_temperature: float
    avg_aqi: float
    avg_humidity: float
    avg_noise: float

class PerformanceMetrics(BaseModel):
    db_type: str
    operation: str
    records: int
    time_taken_sec: float
    throughput_ops_sec: float
    
class ClusterNode(BaseModel):
    address: str
    datacenter: str
    rack: str
    status: str
    state: str

class ConsistencyMetric(BaseModel):
    consistency_level: str
    read_latency_ms: float
    write_latency_ms: float
    success: bool
