import React from 'react';
import { FiCode, FiZap, FiCheck } from 'react-icons/fi';

interface CodeGeneratorProps {
  onGenerate: (prompt: string, language: string, complexity: string, framework?: string) => void;
  loading: boolean;
}

export default function CodeGenerator({ onGenerate, loading }: CodeGeneratorProps) {
  const [prompt, setPrompt] = React.useState('');
  const [language, setLanguage] = React.useState('python');
  const [complexity, setComplexity] = React.useState('intermediate');
  const [framework, setFramework] = React.useState('');

  const languages = ['python', 'javascript', 'typescript', 'go', 'java', 'csharp', 'rust', 'php'];

  const frameworks: Record<string, string[]> = {
    python: ['FastAPI', 'Django', 'Flask'],
    javascript: ['React', 'Vue', 'Node.js', 'Express'],
    typescript: ['React', 'Angular', 'Node.js'],
    go: ['Gin', 'Echo'],
    java: ['Spring', 'Quarkus'],
    csharp: ['.NET', 'ASP.NET Core'],
    rust: ['Tokio', 'Axum'],
    php: ['Laravel', 'Symfony'],
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!prompt.trim()) {
      alert('Please enter a prompt');
      return;
    }
    onGenerate(prompt, language, complexity, framework);
  };

  return (
    <div className="bg-secondary rounded-lg p-6 glass-effect border border-gray-700">
      <div className="flex items-center space-x-2 mb-6">
        <FiCode className="w-6 h-6 text-primary" />
        <h2 className="text-2xl font-bold text-white">Code Generator</h2>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Prompt */}
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-2">
            Code Prompt
          </label>
          <textarea
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            placeholder="Describe the code you want to generate..."
            className="w-full px-4 py-3 bg-gray-900 border border-gray-700 rounded-lg text-white placeholder-gray-500 focus:border-primary focus:outline-none transition-colors"
            rows={4}
            disabled={loading}
          />
          <p className="text-xs text-gray-500 mt-1">
            Minimum 5 characters. Be specific about what you want to generate.
          </p>
        </div>

        {/* Language Selection */}
        <div className="grid md:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Language
            </label>
            <select
              value={language}
              onChange={(e) => {
                setLanguage(e.target.value);
                setFramework('');
              }}
              className="w-full px-4 py-2 bg-gray-900 border border-gray-700 rounded-lg text-white focus:border-primary focus:outline-none transition-colors"
              disabled={loading}
            >
              {languages.map((lang) => (
                <option key={lang} value={lang}>
                  {lang.charAt(0).toUpperCase() + lang.slice(1)}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Complexity Level
            </label>
            <select
              value={complexity}
              onChange={(e) => setComplexity(e.target.value)}
              className="w-full px-4 py-2 bg-gray-900 border border-gray-700 rounded-lg text-white focus:border-primary focus:outline-none transition-colors"
              disabled={loading}
            >
              <option value="beginner">Beginner</option>
              <option value="intermediate">Intermediate</option>
              <option value="advanced">Advanced</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Framework (Optional)
            </label>
            <select
              value={framework}
              onChange={(e) => setFramework(e.target.value)}
              className="w-full px-4 py-2 bg-gray-900 border border-gray-700 rounded-lg text-white focus:border-primary focus:outline-none transition-colors"
              disabled={loading}
            >
              <option value="">Select framework...</option>
              {(frameworks[language] || []).map((fw) => (
                <option key={fw} value={fw}>
                  {fw}
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* Submit Button */}
        <button
          type="submit"
          disabled={loading}
          className="w-full flex items-center justify-center space-x-2 px-6 py-3 bg-primary hover:bg-blue-600 disabled:bg-gray-700 disabled:cursor-not-allowed text-white rounded-lg font-semibold transition-all"
        >
          {loading ? (
            <>
              <div className="animate-spin">
                <FiZap className="w-5 h-5" />
              </div>
              <span>Generating...</span>
            </>
          ) : (
            <>
              <FiCheck className="w-5 h-5" />
              <span>Generate Code</span>
            </>
          )}
        </button>
      </form>
    </div>
  );
}
