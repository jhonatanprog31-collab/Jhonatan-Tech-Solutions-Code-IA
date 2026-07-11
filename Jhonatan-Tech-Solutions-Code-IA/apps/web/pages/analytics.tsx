import React, { useEffect, useState } from 'react';
import Head from 'next/head';
import Header from '@/components/Header';
import Footer from '@/components/Footer';
import { apiService } from '@/lib/api';
import { FiBarChart2, FiTrendingUp } from 'react-icons/fi';

export default function Analytics() {
  const [analytics, setAnalytics] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchAnalytics = async () => {
      try {
        const response = await apiService.getAnalytics();
        setAnalytics(response.data);
      } catch (error) {
        console.error('Error fetching analytics:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchAnalytics();
  }, []);

  if (loading) {
    return (
      <>
        <Header />
        <main className="min-h-screen bg-gradient-to-b from-gray-950 via-secondary to-gray-950 flex items-center justify-center">
          <div className="text-center">
            <div className="animate-spin mb-4">
              <FiTrendingUp className="w-12 h-12 text-primary mx-auto" />
            </div>
            <p className="text-gray-300">Loading analytics...</p>
          </div>
        </main>
        <Footer />
      </>
    );
  }

  return (
    <>
      <Head>
        <title>Analytics - Jhonatan Tech Solutions IA</title>
      </Head>

      <Header />

      <main className="min-h-screen bg-gradient-to-b from-gray-950 via-secondary to-gray-950">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <div className="flex items-center space-x-3 mb-12">
            <FiBarChart2 className="w-8 h-8 text-primary" />
            <h1 className="text-4xl font-bold gradient-text">Analytics</h1>
          </div>

          {analytics ? (
            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
              <div className="glass-effect p-6 rounded-lg border border-gray-700">
                <p className="text-gray-400 text-sm mb-2">Total Applications</p>
                <p className="text-3xl font-bold text-primary">{analytics.total_apps || 0}</p>
              </div>
              <div className="glass-effect p-6 rounded-lg border border-gray-700">
                <p className="text-gray-400 text-sm mb-2">Total Generations</p>
                <p className="text-3xl font-bold text-accent">{analytics.total_generations || 0}</p>
              </div>
              <div className="glass-effect p-6 rounded-lg border border-gray-700">
                <p className="text-gray-400 text-sm mb-2">Active Agents</p>
                <p className="text-3xl font-bold text-primary">{analytics.total_agents || 8}</p>
              </div>
              <div className="glass-effect p-6 rounded-lg border border-gray-700">
                <p className="text-gray-400 text-sm mb-2">Agent Requests</p>
                <p className="text-3xl font-bold text-accent">{analytics.total_agent_requests || 0}</p>
              </div>
            </div>
          ) : null}

          {analytics?.supported_languages && (
            <div className="glass-effect p-6 rounded-lg border border-gray-700">
              <h2 className="text-2xl font-bold mb-4">Supported Languages</h2>
              <div className="grid md:grid-cols-4 gap-4">
                {analytics.supported_languages.map((lang: string) => (
                  <div key={lang} className="bg-gray-900 p-4 rounded-lg text-center">
                    <code className="text-primary font-semibold">
                      {lang.charAt(0).toUpperCase() + lang.slice(1)}
                    </code>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </main>

      <Footer />
    </>
  );
}
