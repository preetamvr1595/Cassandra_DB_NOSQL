import { useState, useEffect } from 'react';
import { Radio, AlertTriangle, Thermometer, Wind, Activity, Bell } from 'lucide-react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

const StatCard = ({ title, value, icon: Icon, colorClass }) => (
  <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6 flex items-center">
    <div className={`p-4 rounded-lg mr-4 ${colorClass}`}>
      <Icon className="w-6 h-6 text-white" />
    </div>
    <div>
      <p className="text-sm font-medium text-slate-500">{title}</p>
      <h3 className="text-2xl font-bold text-slate-900">{value}</h3>
    </div>
  </div>
);

const Dashboard = () => {
  const [metrics, setMetrics] = useState(null);
  const [chartData, setChartData] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [metricsRes, chartsRes, alertsRes] = await Promise.all([
          fetch('http://localhost:8000/api/dashboard/metrics'),
          fetch('http://localhost:8000/api/dashboard/charts'),
          fetch('http://localhost:8000/api/alerts?limit=5')
        ]);
        
        if (!metricsRes.ok) throw new Error('Failed to fetch metrics');
        
        const mData = await metricsRes.json();
        const cData = await chartsRes.json();
        const aData = await alertsRes.json();
        
        setMetrics({
          total_sensors: mData.totalSensors,
          total_readings: mData.totalReadings.toLocaleString(),
          active_alerts: mData.totalAlerts,
          avg_temperature: `${mData.avgTemperature}°C`,
          avg_aqi: mData.avgAQI,
          avg_humidity: `${mData.avgHumidity}%`,
          avg_noise: `${mData.avgNoise || 0} dB`
        });
        
        setChartData(cData.temperatureTrend || []);
        
        setAlerts(aData.map(a => ({
          id: a.alert_id,
          msg: `${a.alert_type} ${a.value} detected at ${a.location}`,
          severity: a.severity,
          time: new Date(a.timestamp).toLocaleTimeString()
        })));
        
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };
    
    fetchData();
  }, []);

  if (loading) return <div className="text-slate-500 p-6">Loading dashboard data from Cassandra...</div>;
  if (error) return <div className="text-red-500 p-6">Error: {error}</div>;
  if (!metrics) return null;

  return (
    <div className="space-y-6">
      {/* Metrics Row */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard title="Total Sensors" value={metrics.total_sensors} icon={Radio} colorClass="bg-blue-500" />
        <StatCard title="Total Readings" value={metrics.total_readings} icon={Activity} colorClass="bg-indigo-500" />
        <StatCard title="Active Alerts" value={metrics.active_alerts} icon={AlertTriangle} colorClass="bg-red-500" />
        <StatCard title="Avg AQI" value={metrics.avg_aqi} icon={Wind} colorClass="bg-teal-500" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mt-8">
        {/* Charts Column */}
        <div className="lg:col-span-2 space-y-6">
          <div className="bg-white p-6 rounded-xl shadow-sm border border-slate-200">
            <h3 className="text-lg font-semibold text-slate-800 mb-6">Temperature Trend Today</h3>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                  <XAxis dataKey="time" stroke="#64748b" fontSize={12} tickLine={false} axisLine={false} />
                  <YAxis stroke="#64748b" fontSize={12} tickLine={false} axisLine={false} />
                  <Tooltip contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }} />
                  <Line type="monotone" dataKey="value" stroke="#f97316" strokeWidth={3} dot={false} activeDot={{ r: 6 }} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>

        {/* Live Alerts Feed Column */}
        <div className="bg-white p-6 rounded-xl shadow-sm border border-slate-200">
          <div className="flex justify-between items-center mb-6">
            <h3 className="text-lg font-semibold text-slate-800 flex items-center">
              <Bell className="w-5 h-5 mr-2 text-red-500" /> Live Alerts
            </h3>
          </div>
          <div className="space-y-4">
            {alerts.length === 0 ? (
              <p className="text-sm text-slate-500">No active alerts at this time.</p>
            ) : (
              alerts.map(a => (
                <div key={a.id} className={`p-4 rounded-lg border-l-4 ${a.severity === 'Critical' ? 'bg-red-50 border-red-500' : 'bg-amber-50 border-amber-500'}`}>
                  <div className="flex justify-between items-start mb-1">
                    <span className={`text-xs font-bold ${a.severity === 'Critical' ? 'text-red-700' : 'text-amber-700'}`}>{a.severity.toUpperCase()}</span>
                    <span className="text-xs text-slate-500">{a.time}</span>
                  </div>
                  <p className="text-sm font-medium text-slate-800">{a.msg}</p>
                </div>
              ))
            )}
            <button className="w-full mt-4 py-2 text-sm text-blue-600 font-medium hover:text-blue-800 transition-colors">
              View All Alerts &rarr;
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;

