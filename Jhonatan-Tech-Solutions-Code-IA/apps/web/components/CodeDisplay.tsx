import React from 'react';
import { FiCopy, FiDownload, FiTrash2 } from 'react-icons/fi';
import { toast } from 'react-toastify';

interface CodeDisplayProps {
  code: string;
  language: string;
  onDelete?: () => void;
}

export default function CodeDisplay({ code, language, onDelete }: CodeDisplayProps) {
  const copyToClipboard = () => {
    navigator.clipboard.writeText(code);
    toast.success('Code copied to clipboard!');
  };

  const downloadCode = () => {
    const element = document.createElement('a');
    const file = new Blob([code], { type: 'text/plain' });
    element.href = URL.createObjectURL(file);
    
    const extensions: Record<string, string> = {
      python: 'py',
      javascript: 'js',
      typescript: 'ts',
      go: 'go',
      java: 'java',
      csharp: 'cs',
      rust: 'rs',
      php: 'php',
    };
    
    element.download = `generated_code.${extensions[language] || 'txt'}`;
    document.body.appendChild(element);
    element.click();
    document.body.removeChild(element);
    toast.success('Code downloaded!');
  };

  return (
    <div className="bg-secondary rounded-lg overflow-hidden border border-gray-700">
      {/* Header */}
      <div className="flex justify-between items-center px-4 py-3 bg-gray-900 border-b border-gray-700">
        <span className="text-sm font-semibold text-primary uppercase">
          {language}
        </span>
        <div className="flex space-x-2">
          <button
            onClick={copyToClipboard}
            className="p-2 hover:bg-gray-800 rounded transition-colors text-gray-300 hover:text-primary"
            title="Copy to clipboard"
          >
            <FiCopy className="w-4 h-4" />
          </button>
          <button
            onClick={downloadCode}
            className="p-2 hover:bg-gray-800 rounded transition-colors text-gray-300 hover:text-primary"
            title="Download code"
          >
            <FiDownload className="w-4 h-4" />
          </button>
          {onDelete && (
            <button
              onClick={onDelete}
              className="p-2 hover:bg-gray-800 rounded transition-colors text-gray-300 hover:text-red-500"
              title="Delete code"
            >
              <FiTrash2 className="w-4 h-4" />
            </button>
          )}
        </div>
      </div>

      {/* Code */}
      <pre className="p-4 overflow-x-auto bg-gray-950">
        <code className="text-sm text-gray-100 font-mono leading-relaxed">
          {code}
        </code>
      </pre>
    </div>
  );
}
