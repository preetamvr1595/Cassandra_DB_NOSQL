import { useState, useEffect } from 'react';
import axios from 'axios';
import { Layers, CheckCircle2, XCircle } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const Consistency = () => {
  const [running, setRunning] = useState(false);
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchResults = async () => {
    try {
      const response = await axios.get('http://localhost:8000/api/consistency/results');
      if (response.data && response.data.length > 0) {
        const formatted = response.data.map(item => ({
          consistency_level: item.consistencyLevel,
          read_latency_ms: item.readLatency,
          write_latency_ms: item.writeLatency,
          success: item.availability === '100%',
          availability: item.availability
        }));
        setResults(formatted);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchResults();
  }, []);

  const runTest = async () => {
    setRunning(true);
    setError(null);
    try {
      await axios.post('http://localhost:8000/api/consistency/test');
      await fetchResults();
    } catch (err) {
      setError(err.message);
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
        <div>
          <h2 className="text-xl font-semibold text-slate-800">Cassandra Consistency Testing</h2>
          <p className="text-slate-500 text-sm mt-1">Evaluate latency trade-offs for ONE, QUORUM, and ALL consistency levels.</p>
        </div>
        <button 
          onClick={runTest}
          disabled={running}
          className={`px-6 py-2.5 rounded-lg font-medium text-white transition-colors flex items-center ${
            running ? 'bg-slate-400 cursor-not-allowed' : 'bg-indigo-600 hover:bg-indigo-700 shadow-sm'
          }`}
        >
          {running ? 'Testing Consistency...' : 'Run Consistency Test'}
        </button>
      </div>

      {error && <div className="p-4 text-red-500 bg-red-50 rounded-lg">{error}</div>}

      {!loading && !results && !error && (
        <div className="p-6 text-slate-500 bg-white border border-slate-200 rounded-xl">No tests run yet. Click 'Run Consistency Test' to start.</div>
      )}

      {results && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
            <h3 className="text-lg font-semibold text-slate-800 mb-6">Latency Comparison (ms)</h3>
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={results} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                  <XAxis dataKey="consistency_level" stroke="#64748b" />
                  <YAxis stroke="#64748b" />
                  <Tooltip cursor={{fill: '#f8fafc'}} contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }} />
                  <Legend wrapperStyle={{ paddingTop: '20px' }} />
                  <Bar dataKey="read_latency_ms" name="Read Latency" fill="#6366f1" radius={[4, 4, 0, 0]} barSize={40} />
                  <Bar dataKey="write_latency_ms" name="Write Latency" fill="#8b5cf6" radius={[4, 4, 0, 0]} barSize={40} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
          
          <div className="space-y-4">
            {results.map((res) => (
              <div key={res.consistency_level} className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
                <div className="flex justify-between items-center mb-3">
                  <div className="flex items-center">
                    <Layers className="w-5 h-5 text-indigo-500 mr-2" />
                    <h4 className="font-semibold text-slate-800">Level: {res.consistency_level}</h4>
                  </div>
                  {res.success ? <CheckCircle2 className="w-5 h-5 text-emerald-500" /> : <XCircle className="w-5 h-5 text-red-500" title="Failed due to node topology" />}
                </div>
                <div className="grid grid-cols-2 gap-2 text-sm mb-2">
                  <div className="bg-slate-50 p-2 rounded border border-slate-100">
                    <span className="text-slate-500 block mb-1">Read Latency</span>
                    <span className="font-semibold">{res.success ? `${res.read_latency_ms.toFixed(2)} ms` : 'Failed'}</span>
                  </div>
                  <div className="bg-slate-50 p-2 rounded border border-slate-100">
                    <span className="text-slate-500 block mb-1">Write Latency</span>
                    <span className="font-semibold">{res.success ? `${res.write_latency_ms.toFixed(2)} ms` : 'Failed'}</span>
                  </div>
                </div>
                <div className="text-xs text-slate-500 bg-slate-50 p-2 rounded border border-slate-100">
                  Availability: <span className={`font-semibold ${res.success ? 'text-emerald-600' : 'text-red-600'}`}>{res.availability}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default Consistency;
