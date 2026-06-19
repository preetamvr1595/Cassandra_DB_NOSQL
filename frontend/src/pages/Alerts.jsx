import { useState, useEffect } from 'react';
import axios from 'axios';
import { AlertTriangle, Clock, MapPin } from 'lucide-react';

const Alerts = () => {
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchAlerts = async () => {
      try {
        const response = await axios.get('http://localhost:8000/api/alerts/');
        const formattedAlerts = response.data.map(a => ({
          id: a.alert_id,
          sensor_id: a.sensor_id,
          location: a.location,
          type: a.alert_type,
          value: a.value,
          severity: a.severity,
          time: new Date(a.timestamp).toLocaleString(),
          message: `${a.alert_type} alert triggered at ${a.location}`
        }));
        setAlerts(formattedAlerts);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };
    
    fetchAlerts();
  }, []);

  if (loading) return <div className="p-6">Loading alerts...</div>;
  if (error) return <div className="p-6 text-red-500">Error loading alerts: {error}</div>;

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h2 className="text-xl font-semibold text-slate-800">System Alerts</h2>
        <span className="bg-red-100 text-red-800 px-3 py-1 rounded-full text-sm font-medium">
          {alerts.length} Active Alerts
        </span>
      </div>

      <div className="grid gap-4">
        {alerts.length === 0 ? (
          <div className="p-6 text-slate-500 bg-white rounded-xl border border-slate-200">No active alerts found.</div>
        ) : alerts.map((alert) => (
          <div key={alert.id} className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm flex items-start">
            <div className={`p-3 rounded-full mr-5 ${
              alert.severity === 'Critical' ? 'bg-red-100 text-red-600' :
              alert.severity === 'High' ? 'bg-orange-100 text-orange-600' :
              'bg-amber-100 text-amber-600'
            }`}>
              <AlertTriangle className="w-6 h-6" />
            </div>
            
            <div className="flex-1">
              <div className="flex justify-between items-start mb-1">
                <h3 className="text-lg font-semibold text-slate-900">{alert.message}</h3>
                <span className="flex items-center text-sm text-slate-500">
                  <Clock className="w-4 h-4 mr-1" />
                  {alert.time}
                </span>
              </div>
              
              <div className="flex flex-wrap gap-4 mt-3 text-sm text-slate-600">
                <div className="flex items-center bg-slate-50 px-3 py-1.5 rounded-lg border border-slate-100">
                  <span className="font-medium text-slate-500 mr-2">Sensor:</span> {alert.sensor_id}
                </div>
                <div className="flex items-center bg-slate-50 px-3 py-1.5 rounded-lg border border-slate-100">
                  <MapPin className="w-4 h-4 mr-1 text-slate-400" />
                  {alert.location}
                </div>
                <div className="flex items-center bg-slate-50 px-3 py-1.5 rounded-lg border border-slate-100">
                  <span className="font-medium text-slate-500 mr-2">Recorded Value:</span> 
                  <span className="font-semibold text-slate-900">{alert.value}</span>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default Alerts;
