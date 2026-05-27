import { useEffect, useState } from 'react';
import { API_BASE, api } from '../api/client.js';

export default function ConnectionTest() {
  const [status, setStatus] = useState('testing...');
  const [backendInfo, setBackendInfo] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    const test = async () => {
      try {
        console.log(`Testing API connection to: ${API_BASE}`);
        
        // Test health endpoint
        const healthRes = await fetch(`${API_BASE}/healthz`);
        if (!healthRes.ok) throw new Error(`Health check failed: ${healthRes.status}`);
        const health = await healthRes.json();
        console.log('✓ Health check:', health);
        
        // Test root endpoint
        const rootRes = await api.get('/');
        console.log('✓ Root endpoint:', rootRes.data);
        setBackendInfo(rootRes.data);
        
        setStatus('✅ Connected to Backend!');
      } catch (err) {
        console.error('Connection test failed:', err);
        setError(err.message);
        setStatus('❌ Connection Failed');
      }
    };
    
    test();
  }, []);

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 to-blue-50 flex items-center justify-center p-4">
      <div className="bg-white rounded-lg shadow-xl p-8 max-w-md w-full">
        <h1 className="text-3xl font-bold text-green-700 mb-4">🔗 Connection Status</h1>
        
        <div className="mb-6">
          <p className="text-lg font-semibold text-gray-700">{status}</p>
          {error && (
            <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded text-red-700">
              <p className="font-mono text-sm">{error}</p>
            </div>
          )}
        </div>

        <div className="space-y-4">
          <div>
            <p className="text-sm text-gray-600">Frontend URL:</p>
            <p className="text-lg font-mono bg-blue-50 p-2 rounded">{window.location.origin}</p>
          </div>
          
          <div>
            <p className="text-sm text-gray-600">Backend API URL:</p>
            <p className="text-lg font-mono bg-green-50 p-2 rounded">{API_BASE}</p>
          </div>

          {backendInfo && (
            <div className="bg-green-50 p-4 rounded border border-green-200">
              <p className="text-sm text-gray-600 mb-2">Backend Info:</p>
              <div className="font-mono text-sm space-y-1">
                <p><strong>Name:</strong> {backendInfo.name}</p>
                <p><strong>Version:</strong> {backendInfo.version}</p>
              </div>
            </div>
          )}
        </div>

        <div className="mt-6 pt-6 border-t">
          <p className="text-sm text-gray-600">🟢 Ready to start using the app!</p>
          <p className="text-xs text-gray-500 mt-2">Go to /login to test authentication</p>
        </div>
      </div>
    </div>
  );
}
