import React, { useState } from 'react';
import Head from 'next/head';
import Header from '@/components/Header';
import Footer from '@/components/Footer';
import CodeGenerator from '@/components/CodeGenerator';
import CodeDisplay from '@/components/CodeDisplay';
import { apiService } from '@/lib/api';
import { useCodeStore } from '@/lib/store';
import { toast } from 'react-toastify';
import { FiHistory } from 'react-icons/fi';

export default function Generate() {
  const [loading, setLoading] = useState(false);
  const [currentCode, setCurrentCode] = useState<any>(null);
  const { codes, addCode, removeCode } = useCodeStore();

  const handleGenerate = async (
    prompt: string,
    language: string,
    complexity: string,
    framework?: string
  ) => {
    setLoading(true);
    try {
      const response = await apiService.generateCode(prompt, language, complexity, framework);
      const { id, code } = response.data;

      const codeEntry = {
        id,
        code,
        language,
        prompt,
        complexity,
        timestamp: new Date().toISOString(),
      };

      setCurrentCode(codeEntry);
      addCode(codeEntry);
      toast.success('Code generated successfully!');
    } catch (error: any) {
      const message = error.response?.data?.detail || 'Failed to generate code';
      toast.error(message);
      console.error('Error:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteCode = (id: string) => {
    removeCode(id);
    if (currentCode?.id === id) {
      setCurrentCode(null);
    }
    toast.success('Code deleted');
  };

  return (
    <>
      <Head>
        <title>Code Generator - Jhonatan Tech Solutions IA</title>
        <meta name="description" content="Generate code using AI" />
      </Head>

      <Header />

      <main className="min-h-screen bg-gradient-to-b from-gray-950 via-secondary to-gray-950">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <h1 className="text-4xl font-bold mb-12 gradient-text">Code Generator</h1>

          <div className="grid lg:grid-cols-3 gap-8">
            {/* Generator */}
            <div className="lg:col-span-2">
              <CodeGenerator onGenerate={handleGenerate} loading={loading} />
            </div>

            {/* History */}
            <div className="lg:col-span-1">
              <div className="bg-secondary rounded-lg p-6 glass-effect border border-gray-700 sticky top-24">
                <div className="flex items-center space-x-2 mb-4">
                  <FiHistory className="w-5 h-5 text-primary" />
                  <h3 className="text-lg font-semibold">Recent Codes ({codes.length})</h3>
                </div>
                <div className="space-y-2 max-h-96 overflow-y-auto">
                  {codes.length === 0 ? (
                    <p className="text-gray-500 text-sm">No codes generated yet</p>
                  ) : (
                    codes.map((code) => (
                      <div
                        key={code.id}
                        onClick={() => setCurrentCode(code)}
                        className={`p-3 rounded-lg cursor-pointer transition-all ${
                          currentCode?.id === code.id
                            ? 'bg-primary text-white'
                            : 'bg-gray-900 hover:bg-gray-800'
                        }`}
                      >
                        <div className="text-sm font-semibold uppercase">{code.language}</div>
                        <div className="text-xs text-gray-400 truncate">{code.prompt}</div>
                        <div className="text-xs mt-1 opacity-75">{code.complexity}</div>
                      </div>
                    ))
                  )}
                </div>
              </div>
            </div>
          </div>

          {/* Code Display */}
          {currentCode && (
            <div className="mt-8">
              <h2 className="text-2xl font-bold mb-4">Generated Code</h2>
              <CodeDisplay
                code={currentCode.code}
                language={currentCode.language}
                onDelete={() => handleDeleteCode(currentCode.id)}
              />
            </div>
          )}
        </div>
      </main>

      <Footer />
    </>
  );
}
