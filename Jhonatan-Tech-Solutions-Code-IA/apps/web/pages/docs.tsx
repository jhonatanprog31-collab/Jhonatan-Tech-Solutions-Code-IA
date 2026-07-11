import React from 'react';
import Head from 'next/head';
import Header from '@/components/Header';
import Footer from '@/components/Footer';
import Link from 'next/link';

export default function Docs() {
  return (
    <>
      <Head>
        <title>Documentation - Jhonatan Tech Solutions IA</title>
      </Head>

      <Header />

      <main className="min-h-screen bg-gradient-to-b from-gray-950 via-secondary to-gray-950">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <h1 className="text-4xl font-bold mb-8 gradient-text">Documentation</h1>

          <div className="space-y-8">
            {/* Getting Started */}
            <section className="glass-effect p-6 rounded-lg border border-gray-700">
              <h2 className="text-2xl font-bold mb-4 text-primary">Getting Started</h2>
              <div className="space-y-3 text-gray-300">
                <p>
                  Jhonatan Tech Solutions IA is an AI-powered code generation platform that supports 8 programming languages.
                </p>
                <p>
                  To get started, head to the <Link href="/generate" className="text-primary hover:underline">Code Generator</Link> page and describe the code you want to create.
                </p>
                <p>
                  Choose your preferred programming language, complexity level, and framework (if applicable).
                </p>
              </div>
            </section>

            {/* Features */}
            <section className="glass-effect p-6 rounded-lg border border-gray-700">
              <h2 className="text-2xl font-bold mb-4 text-primary">Features</h2>
              <ul className="space-y-2 text-gray-300">
                <li>✓ Support for 8 programming languages</li>
                <li>✓ 3 complexity levels (Beginner, Intermediate, Advanced)</li>
                <li>✓ Framework-specific code generation</li>
                <li>✓ Code analysis and optimization suggestions</li>
                <li>✓ Best practices for each language</li>
                <li>✓ Real-time analytics dashboard</li>
              </ul>
            </section>

            {/* Supported Languages */}
            <section className="glass-effect p-6 rounded-lg border border-gray-700">
              <h2 className="text-2xl font-bold mb-4 text-primary">Supported Languages</h2>
              <div className="grid md:grid-cols-2 gap-4 text-gray-300">
                <div>
                  <h3 className="font-semibold text-primary mb-2">Backend</h3>
                  <ul className="space-y-1">
                    <li>• Python (FastAPI, Django, Flask)</li>
                    <li>• Go (Gin, Echo)</li>
                    <li>• Java (Spring, Quarkus)</li>
                    <li>• PHP (Laravel, Symfony)</li>
                  </ul>
                </div>
                <div>
                  <h3 className="font-semibold text-primary mb-2">Frontend</h3>
                  <ul className="space-y-1">
                    <li>• JavaScript (React, Vue, Express)</li>
                    <li>• TypeScript (React, Angular)</li>
                    <li>• C# (.NET, ASP.NET Core)</li>
                    <li>• Rust (Tokio, Axum)</li>
                  </ul>
                </div>
              </div>
            </section>

            {/* Complexity Levels */}
            <section className="glass-effect p-6 rounded-lg border border-gray-700">
              <h2 className="text-2xl font-bold mb-4 text-primary">Complexity Levels</h2>
              <div className="space-y-4">
                <div>
                  <h3 className="font-semibold text-accent mb-2">Beginner</h3>
                  <p className="text-gray-400">
                    Simple, well-structured code with clear comments. Perfect for learning and prototyping.
                  </p>
                </div>
                <div>
                  <h3 className="font-semibold text-accent mb-2">Intermediate</h3>
                  <p className="text-gray-400">
                    Production-ready code with error handling, best practices, and type hints.
                  </p>
                </div>
                <div>
                  <h3 className="font-semibold text-accent mb-2">Advanced</h3>
                  <p className="text-gray-400">
                    Optimized code with advanced patterns, concurrency support, and performance optimizations.
                  </p>
                </div>
              </div>
            </section>

            {/* Tips */}
            <section className="glass-effect p-6 rounded-lg border border-gray-700">
              <h2 className="text-2xl font-bold mb-4 text-primary">Tips for Best Results</h2>
              <ul className="space-y-2 text-gray-300">
                <li>✓ Be specific and detailed in your code descriptions</li>
                <li>✓ Mention the purpose and context of the code</li>
                <li>✓ Specify frameworks and libraries you want to use</li>
                <li>✓ Mention any specific requirements or constraints</li>
                <li>✓ Choose the complexity level matching your use case</li>
                <li>✓ Review and customize generated code as needed</li>
              </ul>
            </section>

            {/* API Documentation */}
            <section className="glass-effect p-6 rounded-lg border border-gray-700">
              <h2 className="text-2xl font-bold mb-4 text-primary">API Documentation</h2>
              <p className="text-gray-300 mb-4">
                For developers who want to integrate with the API directly:
              </p>
              <a
                href="http://localhost:8000/docs"
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center space-x-2 px-4 py-2 bg-primary hover:bg-blue-600 text-white rounded-lg transition-colors"
              >
                <span>View API Docs</span>
                <span>→</span>
              </a>
            </section>

            {/* Support */}
            <section className="glass-effect p-6 rounded-lg border border-gray-700">
              <h2 className="text-2xl font-bold mb-4 text-primary">Need Help?</h2>
              <p className="text-gray-300">
                Have questions or suggestions? Contact us at{' '}
                <a href="mailto:contact@jhonatan.tech" className="text-primary hover:underline">
                  contact@jhonatan.tech
                </a>
              </p>
            </section>
          </div>
        </div>
      </main>

      <Footer />
    </>
  );
}
