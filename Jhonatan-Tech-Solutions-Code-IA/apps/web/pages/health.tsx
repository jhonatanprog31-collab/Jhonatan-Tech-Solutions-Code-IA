import React from 'react';
import Head from 'next/head';

interface HealthData {
  status?: string;
  service?: string;
  version?: string;
  timestamp?: string;
  error?: string;
}

export default function Health() {
  const [status, setStatus] = React.useState('loading');
  const [data, setData] = React.useState<HealthData | null>(null);

  React.useEffect(() => {
    const checkHealth = async () => {
      try {
        const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
        const response = await fetch(`${apiUrl}/health`);
        if (response.ok) {
          const json = await response.json();
          setData(json);
          setStatus('healthy');
        } else {
          setStatus('unhealthy');
        }
      } catch (error: unknown) {
        setStatus('error');
        if (error instanceof Error) {
          setData({ error: error.message });
        } else {
          setData({ error: 'Unknown error occurred' });
        }
      }
    };

    checkHealth();
    const interval = setInterval(checkHealth, 30000);
    return () => clearInterval(interval);
  }, []);

  return (
    <>
      <Head>
        <title>Health Check - JHONATAN CODE AI</title>
      </Head>
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center p-4">
        <div className="bg-white rounded-lg shadow-xl p-8 max-w-md w-full">
          <h1 className="text-3xl font-bold text-center mb-6 text-gray-800">
            Health Check
          </h1>
          
          <div className={`p-4 rounded-lg mb-6 ${
            status === 'healthy' ? 'bg-green-100 border-2 border-green-500' :
            status === 'loading' ? 'bg-yellow-100 border-2 border-yellow-500' :
            'bg-red-100 border-2 border-red-500'
          }`}>
            <div className="flex items-center justify-center gap-2">
              <div className={`w-4 h-4 rounded-full ${
                status === 'healthy' ? 'bg-green-500' :
                status === 'loading' ? 'bg-yellow-500 animate-pulse' :
                'bg-red-500'
              }`}></div>
              <span className={`font-semibold ${
                status === 'healthy' ? 'text-green-700' :
                status === 'loading' ? 'text-yellow-700' :
                'text-red-700'
              }`}>
                {status === 'healthy' ? 'Healthy' :
                 status === 'loading' ? 'Loading...' :
                 'Unhealthy'}
              </span>
            </div>
          </div>

          {data && (
            <div className="space-y-3 text-sm">
              {data.service && (
                <div className="flex justify-between">
                  <span className="text-gray-600">Service:</span>
                  <span className="font-mono text-gray-900">{data.service}</span>
                </div>
              )}
              {data.version && (
                <div className="flex justify-between">
                  <span className="text-gray-600">Version:</span>
                  <span className="font-mono text-gray-900">{data.version}</span>
                </div>
              )}
              {data.timestamp && (
                <div className="flex justify-between">
                  <span className="text-gray-600">Timestamp:</span>
                  <span className="font-mono text-gray-900">
                    {new Date(data.timestamp).toLocaleString()}
                  </span>
                </div>
              )}
              {data.error && (
                <div className="text-red-600 font-mono">{data.error}</div>
              )}
            </div>
          )}

          <div className="mt-6 text-center text-xs text-gray-500">
            Auto-refreshing every 30 seconds
          </div>
        </div>
      </div>
    </>
  );
}
