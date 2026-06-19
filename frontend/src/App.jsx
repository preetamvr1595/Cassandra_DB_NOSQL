import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import Sensors from './pages/Sensors';
import Alerts from './pages/Alerts';
import Analytics from './pages/Analytics';
import Performance from './pages/Performance';
import SensorMap from './pages/SensorMap';
import Consistency from './pages/Consistency';
import Cluster from './pages/Cluster';
import Reports from './pages/Reports';

// Need to import leaflet css for the map to work properly
import 'leaflet/dist/leaflet.css';

function App() {
  return (
    <Router>
      <Layout>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/map" element={<SensorMap />} />
          <Route path="/sensors" element={<Sensors />} />
          <Route path="/alerts" element={<Alerts />} />
          <Route path="/analytics" element={<Analytics />} />
          <Route path="/performance" element={<Performance />} />
          <Route path="/consistency" element={<Consistency />} />
          <Route path="/cluster" element={<Cluster />} />
          <Route path="/reports" element={<Reports />} />
        </Routes>
      </Layout>
    </Router>
  );
}

export default App;
