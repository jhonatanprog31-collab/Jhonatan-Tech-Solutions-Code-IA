import React, { useEffect, useState } from 'react';
import Head from 'next/head';
import Header from '@/components/Header';
import Footer from '@/components/Footer';
import { apiService } from '@/lib/api';
import { FiArrowRight, FiCode, FiZap, FiShield } from 'react-icons/fi';
import Link from 'next/link';

export default function Home() {
  const [stats, setStats] = useState({ total_agents: 0, total_apps: 0, total_generations: 0 });
  const [languages, setLanguages] = useState<string[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [statsRes, langsRes] = await Promise.all([
          apiService.getStatus(),
          apiService.getLanguages(),
        ]);
        setStats(statsRes.data);
        setLanguages(langsRes.data.languages);
      } catch (error) {
        console.error('Error fetching data:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, []);

  return (
    <>
      <Head>
        <title>Jhonatan Tech Solutions IA - AI Code Generator</title>
        <meta name="description" content="Generate code in 8 programming languages with AI-powered code generation" />
      </Head>

      <Header />

      <main className="min-h-screen bg-gradient-to-b from-gray-950 via-secondary to-gray-950">
        {/* Hero Section */}
        <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20 text-center">
          <h1 className="text-5xl md:text-6xl font-bold mb-6 gradient-text">
            AI-Powered Code Generation
          </h1>
          <p className="text-xl text-gray-300 mb-8 max-w-3xl mx-auto">
            Generate production-ready code in 8 programming languages with just a description. 
            Powered by specialized AI agents for each language.
          </p>
          <Link
            href="/generate"
            className="inline-flex items-center space-x-2 px-8 py-4 bg-primary hover:bg-blue-600 text-white rounded-lg font-semibold transition-all transform hover:scale-105"
          >
            <span>Start Generating</span>
            <FiArrowRight className="w-5 h-5" />
          </Link>
        </section>

        {/* Stats Section */}
        <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <div className="grid md:grid-cols-3 gap-6">
            <div className="glass-effect p-6 rounded-lg text-center">
              <div className="text-3xl font-bold text-primary mb-2">{stats.total_agents || 8}</div>
              <p className="text-gray-300">Specialized Agents</p>
            </div>
            <div className="glass-effect p-6 rounded-lg text-center">
              <div className="text-3xl font-bold text-accent mb-2">{stats.total_apps || 0}</div>
              <p className="text-gray-300">Applications Created</p>
            </div>
            <div className="glass-effect p-6 rounded-lg text-center">
              <div className="text-3xl font-bold text-primary mb-2">{stats.total_generations || 0}</div>
              <p className="text-gray-300">Code Generations</p>
            </div>
          </div>
        </section>

        {/* Features Section */}
        <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
          <h2 className="text-3xl font-bold text-center mb-12">Why Choose Jhonatan Tech Solutions IA?</h2>
          <div className="grid md:grid-cols-3 gap-8">
            <div className="glass-effect p-6 rounded-lg">
              <FiCode className="w-12 h-12 text-primary mb-4" />
              <h3 className="text-xl font-semibold mb-2">8 Languages Supported</h3>
              <p className="text-gray-300">
                Generate code in Python, JavaScript, TypeScript, Go, Java, C#, Rust, and PHP.
              </p>
            </div>
            <div className="glass-effect p-6 rounded-lg">
              <FiZap className="w-12 h-12 text-accent mb-4" />
              <h3 className="text-xl font-semibold mb-2">3 Complexity Levels</h3>
              <p className="text-gray-300">
                Choose between Beginner, Intermediate, and Advanced code generation.
              </p>
            </div>
            <div className="glass-effect p-6 rounded-lg">
              <FiShield className="w-12 h-12 text-primary mb-4" />
              <h3 className="text-xl font-semibold mb-2">Production Ready</h3>
              <p className="text-gray-300">
                All generated code includes best practices and error handling.
              </p>
            </div>
          </div>
        </section>

        {/* Languages Section */}
        {languages.length > 0 && (
          <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20 bg-secondary rounded-lg">
            <h2 className="text-3xl font-bold text-center mb-12">Supported Languages</h2>
            <div className="grid md:grid-cols-4 gap-4">
              {languages.map((lang) => (
                <div key={lang} className="bg-gray-900 p-4 rounded-lg text-center hover:bg-gray-800 transition-colors cursor-pointer">
                  <code className="text-primary font-semibold text-lg">
                    {lang.charAt(0).toUpperCase() + lang.slice(1)}
                  </code>
                </div>
              ))}
            </div>
          </section>
        )}

        {/* CTA Section */}
        <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20 text-center">
          <h2 className="text-3xl font-bold mb-6">Ready to Generate Code?</h2>
          <p className="text-xl text-gray-300 mb-8">
            Start using Jhonatan Tech Solutions IA today and accelerate your development.
          </p>
          <Link
            href="/generate"
            className="inline-flex items-center space-x-2 px-8 py-4 bg-accent hover:bg-yellow-500 text-secondary rounded-lg font-semibold transition-all transform hover:scale-105"
          >
            <span>Try Now for Free</span>
            <FiArrowRight className="w-5 h-5" />
          </Link>
        </section>
      </main>

      <Footer />
    </>
  );
}
