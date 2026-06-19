import { useState, useEffect } from 'react';
import { Server, CheckCircle2, AlertCircle } from 'lucide-react';

const Cluster = () => {
  const [nodes, setNodes] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Simulate /api/cluster/status
    setTimeout(() => {
      setNodes([
        { address: '172.18.0.2', datacenter: 'DC1', rack: 'Rack1', status: 'UP', state: 'NORMAL' },
        { address: '172.18.0.3', datacenter: 'DC1', rack: 'Rack1', status: 'UP', state: 'NORMAL' },
        { address: '172.18.0.4', datacenter: 'DC1', rack: 'Rack1', status: 'UP', state: 'NORMAL' },
      ]);
      setLoading(false);
    }, 800);
  }, []);

  return (
    <div className="space-y-6">
      <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
        <h2 className="text-xl font-semibold text-slate-800 mb-2">Cassandra Cluster Status</h2>
        <div className="flex gap-4 mt-4">
          <div className="bg-blue-50 px-4 py-2 rounded-lg border border-blue-100 flex items-center">
            <span className="text-blue-800 font-medium mr-2">Replication Factor:</span>
            <span className="bg-blue-200 text-blue-900 px-2 py-0.5 rounded font-bold">3</span>
          </div>
          <div className="bg-emerald-50 px-4 py-2 rounded-lg border border-emerald-100 flex items-center">
            <span className="text-emerald-800 font-medium mr-2">Cluster Health:</span>
            <span className="text-emerald-700 font-bold flex items-center"><CheckCircle2 className="w-4 h-4 mr-1"/> Healthy</span>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {loading ? (
          <div className="col-span-3 text-center py-10 text-slate-500">Loading cluster topology...</div>
        ) : nodes.map((node, i) => (
          <div key={i} className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
            <div className={`h-2 ${node.status === 'UP' ? 'bg-emerald-500' : 'bg-red-500'}`}></div>
            <div className="p-6">
              <div className="flex justify-between items-start mb-4">
                <div className="flex items-center">
                  <Server className="w-8 h-8 text-slate-400 mr-3" />
                  <div>
                    <h3 className="font-bold text-slate-800">Node {i + 1}</h3>
                    <p className="text-sm text-slate-500">{node.address}</p>
                  </div>
                </div>
                <span className={`px-2.5 py-1 rounded-full text-xs font-bold ${
                  node.status === 'UP' ? 'bg-emerald-100 text-emerald-800' : 'bg-red-100 text-red-800'
                }`}>
                  {node.status}
                </span>
              </div>
              
              <div className="space-y-3 mt-6">
                <div className="flex justify-between text-sm">
                  <span className="text-slate-500">Datacenter</span>
                  <span className="font-medium text-slate-900">{node.datacenter}</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-slate-500">Rack</span>
                  <span className="font-medium text-slate-900">{node.rack}</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-slate-500">State</span>
                  <span className="font-medium text-slate-900">{node.state}</span>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default Cluster;
