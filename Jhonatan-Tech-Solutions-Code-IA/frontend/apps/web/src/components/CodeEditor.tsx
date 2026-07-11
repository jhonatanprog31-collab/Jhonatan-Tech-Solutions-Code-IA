// CHECKPOINT 3 - React Frontend - CodeEditor Component
// Monaco Editor integration for code editing

import React, { useState, useRef, useEffect } from 'react';
import { Box, Button, Select, MenuItem, Card, Stack, Alert } from '@mui/material';
import Editor from '@monaco-editor/react';
import { useAgent } from '../hooks/useAgent';

interface CodeEditorProps {
  onGenerate: (code: string, language: string) => void;
  onAnalyze: (code: string, language: string) => void;
  onRefactor: (code: string, language: string) => void;
}

const CodeEditor: React.FC<CodeEditorProps> = ({ onGenerate, onAnalyze, onRefactor }) => {
  const [code, setCode] = useState('// Write your code here\n');
  const [language, setLanguage] = useState('python');
  const [prompt, setPrompt] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const editorRef = useRef<any>(null);
  const { generateCode, analyzeCode, refactorCode } = useAgent();

  const languages = [
    { value: 'python', label: 'Python' },
    { value: 'javascript', label: 'JavaScript' },
    { value: 'typescript', label: 'TypeScript' },
    { value: 'go', label: 'Go' },
    { value: 'java', label: 'Java' },
    { value: 'csharp', label: 'C#' },
    { value: 'rust', label: 'Rust' },
    { value: 'php', label: 'PHP' },
  ];

  const handleGenerate = async () => {
    try {
      setLoading(true);
      setError(null);
      const result = await generateCode(prompt, language);
      setCode(result);
      onGenerate(result, language);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleAnalyze = async () => {
    try {
      setLoading(true);
      setError(null);
      await analyzeCode(code, language);
      onAnalyze(code, language);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleRefactor = async () => {
    try {
      setLoading(true);
      setError(null);
      const result = await refactorCode(code, language);
      setCode(result);
      onRefactor(result, language);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Card sx={{ height: '100%', display: 'flex', flexDirection: 'column', p: 2 }}>
      <Stack spacing={2} sx={{ flexGrow: 1 }}>
        {error && <Alert severity="error">{error}</Alert>}

        {/* Language Selector */}
        <Box sx={{ display: 'flex', gap: 2, alignItems: 'center' }}>
          <Select
            value={language}
            onChange={(e) => setLanguage(e.target.value)}
            size="small"
            sx={{ minWidth: 120 }}
          >
            {languages.map((lang) => (
              <MenuItem key={lang.value} value={lang.value}>
                {lang.label}
              </MenuItem>
            ))}
          </Select>
        </Box>

        {/* Code Input */}
        <Box sx={{ flexGrow: 1, border: '1px solid #ddd', borderRadius: 1 }}>
          <Editor
            height="400px"
            defaultLanguage={language}
            language={language}
            value={code}
            onChange={(value) => setCode(value || '')}
            theme="vs-dark"
            options={{
              minimap: { enabled: false },
              wordWrap: 'on',
              fontSize: 13,
              tabSize: 2,
            }}
            onMount={(editor) => {
              editorRef.current = editor;
            }}
          />
        </Box>

        {/* Prompt Input */}
        <Box>
          <label>Prompt (for generation):</label>
          <input
            type="text"
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            placeholder="Describe what you want to generate..."
            style={{
              width: '100%',
              padding: '8px',
              marginTop: '4px',
              borderRadius: '4px',
              border: '1px solid #ddd',
            }}
          />
        </Box>

        {/* Action Buttons */}
        <Stack direction="row" spacing={2}>
          <Button
            variant="contained"
            color="primary"
            onClick={handleGenerate}
            disabled={loading || !prompt}
          >
            Generate
          </Button>
          <Button
            variant="outlined"
            color="primary"
            onClick={handleAnalyze}
            disabled={loading || !code}
          >
            Analyze
          </Button>
          <Button
            variant="outlined"
            color="success"
            onClick={handleRefactor}
            disabled={loading || !code}
          >
            Refactor
          </Button>
        </Stack>
      </Stack>
    </Card>
  );
};

export default CodeEditor;
