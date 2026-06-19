import { useState, useEffect } from 'react';
import axios from 'axios';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { DatabaseZap, Database } from 'lucide-react';

const Performance = () => {
  const [running, setRunning] = useState(false);
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchComparison = async () => {
    try {
      const response = await axios.get('http://localhost:8000/api/performance/comparison');
      const data = response.data;
      
      if (data.cassandra.insertTime > 0 || data.mongodb.insertTime > 0) {
        setResults([
          { operation: 'Write Throughput', Cassandra: data.cassandra.throughput, MongoDB: data.mongodb.throughput },
          { operation: 'Read Time (s)', Cassandra: data.cassandra.readTime, MongoDB: data.mongodb.readTime },
        ]);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchComparison();
  }, []);

  const runBenchmark = async () => {
    setRunning(true);
    setError(null);
    try {
      await axios.post('http://localhost:8000/api/benchmark/run');
      await fetchComparison();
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
          <h2 className="text-xl font-semibold text-slate-800">Database Performance Benchmark</h2>
          <p className="text-slate-500 text-sm mt-1">Compare throughput (ops/sec) between Apache Cassandra and MongoDB.</p>
        </div>
        <button 
          onClick={runBenchmark}
          disabled={running}
          className={`px-6 py-2.5 rounded-lg font-medium text-white transition-colors flex items-center ${
            running ? 'bg-slate-400 cursor-not-allowed' : 'bg-blue-600 hover:bg-blue-700 shadow-sm'
          }`}
        >
          {running ? 'Running Test (20k rows)...' : 'Run Benchmark'}
        </button>
      </div>
      
      {error && <div className="p-4 text-red-500 bg-red-50 rounded-lg">{error}</div>}

      {!loading && !results && !error && (
        <div className="p-6 text-slate-500 bg-white border border-slate-200 rounded-xl">No benchmarks run yet. Click 'Run Benchmark' to start.</div>
      )}

      {results && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
            <h3 className="text-lg font-semibold text-slate-800 mb-6">Throughput Comparison (ops/sec)</h3>
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={[results[0]]} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                  <XAxis dataKey="operation" stroke="#64748b" />
                  <YAxis stroke="#64748b" />
                  <Tooltip cursor={{fill: '#f8fafc'}} contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }} />
                  <Legend wrapperStyle={{ paddingTop: '20px' }} />
                  <Bar dataKey="Cassandra" fill="#3b82f6" radius={[4, 4, 0, 0]} barSize={80} />
                  <Bar dataKey="MongoDB" fill="#10b981" radius={[4, 4, 0, 0]} barSize={80} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
          
          <div className="space-y-4">
            <div className="bg-blue-50 border border-blue-100 rounded-xl p-6">
              <div className="flex items-center mb-3">
                <DatabaseZap className="w-6 h-6 text-blue-600 mr-2" />
                <h4 className="font-semibold text-blue-900">Apache Cassandra</h4>
              </div>
              <p className="text-sm text-blue-800 mb-4">Primary database optimized for high-velocity time-series writes.</p>
              <div className="grid grid-cols-2 gap-4">
                <div className="bg-white p-3 rounded-lg border border-blue-100 shadow-sm">
                  <div className="text-xs text-slate-500 font-medium">Write Throughput</div>
                  <div className="text-xl font-bold text-slate-800">{Math.round(results[0].Cassandra)} <span className="text-xs font-normal text-slate-500">ops/sec</span></div>
                </div>
                <div className="bg-white p-3 rounded-lg border border-blue-100 shadow-sm">
                  <div className="text-xs text-slate-500 font-medium">Read Time</div>
                  <div className="text-xl font-bold text-slate-800">{results[1].Cassandra} <span className="text-xs font-normal text-slate-500">sec</span></div>
                </div>
              </div>
            </div>

            <div className="bg-emerald-50 border border-emerald-100 rounded-xl p-6">
              <div className="flex items-center mb-3">
                <Database className="w-6 h-6 text-emerald-600 mr-2" />
                <h4 className="font-semibold text-emerald-900">MongoDB</h4>
              </div>
              <p className="text-sm text-emerald-800 mb-4">Secondary database used for benchmarking comparison.</p>
              <div className="grid grid-cols-2 gap-4">
                <div className="bg-white p-3 rounded-lg border border-emerald-100 shadow-sm">
                  <div className="text-xs text-slate-500 font-medium">Write Throughput</div>
                  <div className="text-xl font-bold text-slate-800">{Math.round(results[0].MongoDB)} <span className="text-xs font-normal text-slate-500">ops/sec</span></div>
                </div>
                <div className="bg-white p-3 rounded-lg border border-emerald-100 shadow-sm">
                  <div className="text-xs text-slate-500 font-medium">Read Time</div>
                  <div className="text-xl font-bold text-slate-800">{results[1].MongoDB} <span className="text-xs font-normal text-slate-500">sec</span></div>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Performance;
