import { useState, useEffect } from 'react';
import { MapContainer, TileLayer, CircleMarker, Popup } from 'react-leaflet';
import axios from 'axios';

const SensorMap = () => {
  const [sensors, setSensors] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Simulated fetch - in a real app, hit /api/sensors
    setTimeout(() => {
      // Create mock sensors around Bangalore coords for demo
      const baseLat = 12.9716;
      const baseLon = 77.5946;
      const mockSensors = Array.from({ length: 50 }).map((_, i) => {
        const randAlert = Math.random();
        return {
          sensor_id: `S${(i + 1).toString().padStart(3, '0')}`,
          name: `Sensor-${i}`,
          location: "Simulated Area",
          latitude: baseLat + (Math.random() - 0.5) * 0.1,
          longitude: baseLon + (Math.random() - 0.5) * 0.1,
          alertLevel: randAlert > 0.9 ? 'critical' : randAlert > 0.7 ? 'warning' : 'normal',
          temp: (25 + Math.random() * 15).toFixed(1)
        };
      });
      setSensors(mockSensors);
      setLoading(false);
    }, 500);
  }, []);

  if (loading) return <div>Loading Map...</div>;

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden h-[800px] flex flex-col">
      <div className="p-4 border-b border-slate-200 flex justify-between items-center bg-slate-50">
        <h2 className="text-lg font-semibold text-slate-800">Geospatial Sensor Map</h2>
        <div className="flex gap-4 text-sm font-medium">
          <span className="flex items-center"><div className="w-3 h-3 rounded-full bg-emerald-500 mr-2"></div>Normal</span>
          <span className="flex items-center"><div className="w-3 h-3 rounded-full bg-amber-500 mr-2"></div>Warning</span>
          <span className="flex items-center"><div className="w-3 h-3 rounded-full bg-red-500 mr-2"></div>Critical</span>
        </div>
      </div>
      <div className="flex-1 w-full relative z-0">
        <MapContainer center={[12.9716, 77.5946]} zoom={12} style={{ height: '100%', width: '100%' }}>
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />
          {sensors.map(sensor => (
            <CircleMarker
              key={sensor.sensor_id}
              center={[sensor.latitude, sensor.longitude]}
              radius={8}
              pathOptions={{
                color: sensor.alertLevel === 'critical' ? '#ef4444' : sensor.alertLevel === 'warning' ? '#f59e0b' : '#10b981',
                fillColor: sensor.alertLevel === 'critical' ? '#ef4444' : sensor.alertLevel === 'warning' ? '#f59e0b' : '#10b981',
                fillOpacity: 0.7
              }}
            >
              <Popup>
                <div className="font-semibold text-slate-800">{sensor.sensor_id}</div>
                <div className="text-sm text-slate-600">Temp: {sensor.temp}°C</div>
                <div className="text-sm font-medium mt-1">
                  Status: <span className={
                    sensor.alertLevel === 'critical' ? 'text-red-600' : 
                    sensor.alertLevel === 'warning' ? 'text-amber-600' : 'text-emerald-600'
                  }>{sensor.alertLevel.toUpperCase()}</span>
                </div>
              </Popup>
            </CircleMarker>
          ))}
        </MapContainer>
      </div>
    </div>
  );
};

export default SensorMap;
