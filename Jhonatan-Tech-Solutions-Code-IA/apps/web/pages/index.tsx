import React, { useState, useEffect } from 'react';
import axios from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

interface App {
  id: string;
  name: string;
  description: string;
  framework: string;
  created_at: string;
  status: string;
}

export default function Home() {
  const [apps, setApps] = useState<App[]>([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [showCodeModal, setShowCodeModal] = useState(false);
  const [generatedCode, setGeneratedCode] = useState('');
  const [newApp, setNewApp] = useState({ name: '', description: '', framework: 'python' });
  const [codePrompt, setCodePrompt] = useState({ prompt: '', language: 'python', appId: '' });

  useEffect(() => {
    fetchApps();
  }, []);

  const fetchApps = async () => {
    setLoading(true);
    try {
      const res = await axios.get(`${API_URL}/api/apps`);
      setApps(res.data);
    } catch (error) {
      console.error('Error fetching apps:', error);
    } finally {
      setLoading(false);
    }
  };

  const createApp = async () => {
    try {
      await axios.post(`${API_URL}/api/apps`, newApp);
      setShowModal(false);
      setNewApp({ name: '', description: '', framework: 'python' });
      fetchApps();
    } catch (error) {
      alert('Error creating app');
    }
  };

  const deleteApp = async (id: string) => {
    if (confirm('Delete this app?')) {
      try {
        await axios.delete(`${API_URL}/api/apps/${id}`);
        fetchApps();
      } catch (error) {
        alert('Error deleting app');
      }
    }
  };

  const generateCode = async () => {
    try {
      const res = await axios.post(`${API_URL}/api/generate`, codePrompt);
      setGeneratedCode(res.data.code);
      setShowCodeModal(true);
    } catch (error) {
      alert('Error generating code');
    }
  };

  return (
    <div style={{ minHeight: '100vh', backgroundColor: '#111827', color: 'white' }}>
      {/* Header */}
      <div style={{ backgroundColor: '#1F2937', borderBottom: '1px solid #374151', padding: '16px 24px' }}>
        <div style={{ maxWidth: '1200px', margin: '0 auto', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div>
            <h1 style={{ fontSize: '24px', fontWeight: 'bold', background: 'linear-gradient(135deg, #3B82F6, #8B5CF6)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
              JHONATAN CODE AI
            </h1>
            <p style={{ color: '#9CA3AF', fontSize: '14px' }}>AI-Powered Software Engineering Platform</p>
          </div>
          <button onClick={() => setShowModal(true)} style={{ backgroundColor: '#3B82F6', padding: '8px 16px', borderRadius: '8px', border: 'none', color: 'white', cursor: 'pointer' }}>
            + New Application
          </button>
        </div>
      </div>

      {/* Main Content */}
      <div style={{ maxWidth: '1200px', margin: '0 auto', padding: '32px 24px' }}>
        {/* Stats */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '24px', marginBottom: '32px' }}>
          <div style={{ backgroundColor: '#1F2937', padding: '20px', borderRadius: '12px', border: '1px solid #374151' }}>
            <div style={{ color: '#9CA3AF', fontSize: '14px' }}>Total Applications</div>
            <div style={{ fontSize: '36px', fontWeight: 'bold' }}>{apps.length}</div>
          </div>
          <div style={{ backgroundColor: '#1F2937', padding: '20px', borderRadius: '12px', border: '1px solid #374151' }}>
            <div style={{ color: '#9CA3AF', fontSize: '14px' }}>Status</div>
            <div style={{ fontSize: '36px', fontWeight: 'bold', color: '#10B981' }}>● Online</div>
          </div>
        </div>

        {/* Generate Code Section */}
        <div style={{ backgroundColor: '#1F2937', padding: '24px', borderRadius: '12px', border: '1px solid #374151', marginBottom: '32px' }}>
          <h2 style={{ fontSize: '20px', fontWeight: 'bold', marginBottom: '16px' }}>Generate Code with AI</h2>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
            <textarea
              placeholder="Describe what code you want to generate..."
              value={codePrompt.prompt}
              onChange={(e) => setCodePrompt({ ...codePrompt, prompt: e.target.value })}
              style={{ backgroundColor: '#374151', border: '1px solid #4B5563', borderRadius: '8px', padding: '12px', color: 'white', minHeight: '100px' }}
            />
            <div>
              <select
                value={codePrompt.language}
                onChange={(e) => setCodePrompt({ ...codePrompt, language: e.target.value })}
                style={{ width: '100%', backgroundColor: '#374151', border: '1px solid #4B5563', borderRadius: '8px', padding: '8px', color: 'white', marginBottom: '12px' }}
              >
                <option value="python">Python</option>
                <option value="javascript">JavaScript</option>
                <option value="typescript">TypeScript</option>
              </select>
              <select
                value={codePrompt.appId}
                onChange={(e) => setCodePrompt({ ...codePrompt, appId: e.target.value })}
                style={{ width: '100%', backgroundColor: '#374151', border: '1px solid #4B5563', borderRadius: '8px', padding: '8px', color: 'white', marginBottom: '12px' }}
              >
                <option value="">No association</option>
                {apps.map(app => <option key={app.id} value={app.id}>{app.name}</option>)}
              </select>
              <button onClick={generateCode} disabled={!codePrompt.prompt} style={{ width: '100%', backgroundColor: '#8B5CF6', padding: '10px', borderRadius: '8px', border: 'none', color: 'white', cursor: 'pointer' }}>
                Generate Code →
              </button>
            </div>
          </div>
        </div>

        {/* Applications List */}
        <h2 style={{ fontSize: '20px', fontWeight: 'bold', marginBottom: '16px' }}>Your Applications</h2>
        {loading ? (
          <div style={{ textAlign: 'center', padding: '48px', color: '#9CA3AF' }}>Loading...</div>
        ) : apps.length === 0 ? (
          <div style={{ textAlign: 'center', padding: '48px', backgroundColor: '#1F2937', borderRadius: '12px', color: '#9CA3AF' }}>
            No applications yet. Click "New Application" to get started.
          </div>
        ) : (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: '20px' }}>
            {apps.map(app => (
              <div key={app.id} style={{ backgroundColor: '#1F2937', padding: '20px', borderRadius: '12px', border: '1px solid #374151' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start', marginBottom: '12px' }}>
                  <h3 style={{ fontWeight: 'bold', fontSize: '18px' }}>{app.name}</h3>
                  <button onClick={() => deleteApp(app.id)} style={{ color: '#EF4444', background: 'none', border: 'none', cursor: 'pointer' }}>Delete</button>
                </div>
                <p style={{ color: '#9CA3AF', fontSize: '14px', marginBottom: '12px' }}>{app.description || 'No description'}</p>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px' }}>
                  <span style={{ backgroundColor: '#374151', padding: '4px 8px', borderRadius: '4px' }}>{app.framework}</span>
                  <span style={{ color: '#6B7280' }}>{new Date(app.created_at).toLocaleDateString()}</span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Create Modal */}
      {showModal && (
        <div style={{ position: 'fixed', inset: 0, backgroundColor: 'rgba(0,0,0,0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 50 }}>
          <div style={{ backgroundColor: '#1F2937', padding: '24px', borderRadius: '12px', width: '400px', maxWidth: '90%' }}>
            <h2 style={{ fontSize: '20px', fontWeight: 'bold', marginBottom: '16px' }}>Create New Application</h2>
            <input type="text" placeholder="Name" value={newApp.name} onChange={(e) => setNewApp({ ...newApp, name: e.target.value })} style={{ width: '100%', backgroundColor: '#374151', border: '1px solid #4B5563', borderRadius: '8px', padding: '10px', color: 'white', marginBottom: '12px' }} />
            <textarea placeholder="Description" value={newApp.description} onChange={(e) => setNewApp({ ...newApp, description: e.target.value })} style={{ width: '100%', backgroundColor: '#374151', border: '1px solid #4B5563', borderRadius: '8px', padding: '10px', color: 'white', marginBottom: '12px', minHeight: '80px' }} />
            <select value={newApp.framework} onChange={(e) => setNewApp({ ...newApp, framework: e.target.value })} style={{ width: '100%', backgroundColor: '#374151', border: '1px solid #4B5563', borderRadius: '8px', padding: '10px', color: 'white', marginBottom: '20px' }}>
              <option value="python">Python</option>
              <option value="javascript">JavaScript</option>
              <option value="typescript">TypeScript</option>
            </select>
            <div style={{ display: 'flex', gap: '12px' }}>
              <button onClick={createApp} style={{ flex: 1, backgroundColor: '#3B82F6', padding: '10px', borderRadius: '8px', border: 'none', color: 'white', cursor: 'pointer' }}>Create</button>
              <button onClick={() => setShowModal(false)} style={{ flex: 1, backgroundColor: '#4B5563', padding: '10px', borderRadius: '8px', border: 'none', color: 'white', cursor: 'pointer' }}>Cancel</button>
            </div>
          </div>
        </div>
      )}

      {/* Code Modal */}
      {showCodeModal && (
        <div style={{ position: 'fixed', inset: 0, backgroundColor: 'rgba(0,0,0,0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 50 }}>
          <div style={{ backgroundColor: '#1F2937', padding: '24px', borderRadius: '12px', width: '600px', maxWidth: '90%' }}>
            <h2 style={{ fontSize: '20px', fontWeight: 'bold', marginBottom: '16px' }}>Generated Code</h2>
            <pre style={{ backgroundColor: '#111827', padding: '16px', borderRadius: '8px', overflow: 'auto', maxHeight: '400px', fontSize: '12px', color: '#10B981' }}><code>{generatedCode}</code></pre>
            <div style={{ display: 'flex', gap: '12px', marginTop: '20px' }}>
              <button onClick={() => { navigator.clipboard.writeText(generatedCode); alert('Copied!'); }} style={{ flex: 1, backgroundColor: '#3B82F6', padding: '10px', borderRadius: '8px', border: 'none', color: 'white', cursor: 'pointer' }}>Copy Code</button>
              <button onClick={() => setShowCodeModal(false)} style={{ flex: 1, backgroundColor: '#4B5563', padding: '10px', borderRadius: '8px', border: 'none', color: 'white', cursor: 'pointer' }}>Close</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}