import { useEffect, useState } from 'react';
import ApiService from './lib/services/api';

interface ApiStatus {
  status: string;
  version: string;
}

function App() {
  const [apiStatus, setApiStatus] = useState<ApiStatus | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const checkApi = async () => {
      try {
        const res = await ApiService.get('/api/v1/health');
        setApiStatus(res.data);
      } catch (err) {
        console.error('API connection failed:', err);
        setApiStatus({ status: 'disconnected', version: 'N/A' });
      } finally {
        setLoading(false);
      }
    };
    checkApi();
  }, []);

  return (
    <div style={{ minHeight: '100vh', padding: '2rem', background: '#f8fafc' }}>
      <header style={{ textAlign: 'center', marginBottom: '3rem' }}>
        <h1 style={{ fontSize: '2rem', color: '#1e293b' }}>⚡ FastAPI + React Boilerplate</h1>
        <p style={{ color: '#64748b' }}>Production-ready starter kit</p>
      </header>

      <main style={{ maxWidth: '600px', margin: '0 auto' }}>
        <div style={{
          padding: '1.5rem',
          borderRadius: '12px',
          background: apiStatus?.status === 'ok' ? '#f0fdf4' : '#fef2f2',
          border: `1px solid ${apiStatus?.status === 'ok' ? '#86efac' : '#fca5a5'}`
        }}>
          <h3 style={{ margin: '0 0 0.5rem' }}>API Status</h3>
          {loading ? (
            <p>Checking connection...</p>
          ) : (
            <>
              <p><strong>Status:</strong> {apiStatus?.status}</p>
              <p><strong>Version:</strong> {apiStatus?.version}</p>
            </>
          )}
        </div>
      </main>
    </div>
  );
}

export default App;
