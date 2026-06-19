import { useState, useEffect } from 'react';
import axios from 'axios';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

const Analytics = () => {
  const [data, setData] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchReadings = async () => {
      try {
        const response = await axios.get('http://localhost:8000/api/readings/?limit=100');
        // Sort by timestamp and format for chart
        const formattedData = response.data
          .sort((a, b) => new Date(a.timestamp) - new Date(b.timestamp))
          .map(r => ({
            name: new Date(r.timestamp).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'}),
            temp: Math.round(r.temperature),
            hum: Math.round(r.humidity),
            aqi: Math.round(r.aqi),
            noise: Math.round(r.noise_level)
          }));
        setData(formattedData);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };
    fetchReadings();
  }, []);

  if (loading) return <div className="p-6">Loading analytics data...</div>;
  if (error) return <div className="p-6 text-red-500">Error: {error}</div>;

  return (
    <div className="space-y-6">
      <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
        <h3 className="text-lg font-semibold text-slate-800 mb-6">Environmental Overview (Latest 100 Readings)</h3>
        <div className="h-96">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={data}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
              <XAxis dataKey="name" stroke="#64748b" tick={{fontSize: 12}} />
              <YAxis yAxisId="left" stroke="#64748b" tick={{fontSize: 12}} />
              <YAxis yAxisId="right" orientation="right" stroke="#64748b" tick={{fontSize: 12}} />
              <Tooltip contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }} />
              
              <Area yAxisId="left" type="monotone" dataKey="temp" name="Temperature (°C)" stroke="#f97316" fill="#ffedd5" />
              <Area yAxisId="right" type="monotone" dataKey="aqi" name="AQI" stroke="#14b8a6" fill="#ccfbf1" />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
};

export default Analytics;
