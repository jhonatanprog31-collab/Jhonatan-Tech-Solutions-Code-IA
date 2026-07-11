// CHECKPOINT 3 - React Frontend - Services and Hooks
// API service and custom hooks

// services/api.ts
import axios, { AxiosInstance } from 'axios';

class ApiService {
  private instance: AxiosInstance;

  constructor(baseURL: string = process.env.REACT_APP_API_URL || 'http://localhost:8000/api') {
    this.instance = axios.create({
      baseURL,
      timeout: 30000,
    });

    // Add auth interceptor
    this.instance.interceptors.request.use((config) => {
      const token = localStorage.getItem('token');
      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }
      return config;
    });

    // Handle errors
    this.instance.interceptors.response.use(
      (response) => response,
      (error) => {
        if (error.response?.status === 401) {
          localStorage.removeItem('token');
          window.location.href = '/login';
        }
        throw error;
      }
    );
  }

  // Auth endpoints
  async login(email: string, password: string) {
    const response = await this.instance.post('/auth/login', { email, password });
    return response.data;
  }

  async signup(email: string, password: string, name: string) {
    const response = await this.instance.post('/auth/signup', { email, password, name });
    return response.data;
  }

  async logout() {
    await this.instance.post('/auth/logout');
  }

  // Agent endpoints
  async generateCode(prompt: string, language: string, framework?: string) {
    const response = await this.instance.post('/v1/agents/generate', {
      prompt,
      language,
      framework,
    });
    return response.data;
  }

  async analyzeCode(code: string, language: string) {
    const response = await this.instance.post('/v1/agents/analyze', {
      code,
      language,
    });
    return response.data;
  }

  async refactorCode(code: string, language: string, focus?: string) {
    const response = await this.instance.post('/v1/agents/refactor', {
      code,
      language,
      focus,
    });
    return response.data;
  }

  async generateTests(code: string, language: string) {
    const response = await this.instance.post('/v1/agents/generate-tests', {
      code,
      language,
    });
    return response.data;
  }

  async generateDocumentation(code: string, language: string) {
    const response = await this.instance.post('/v1/agents/generate-docs', {
      code,
      language,
    });
    return response.data;
  }

  // Project endpoints
  async getProjects() {
    const response = await this.instance.get('/v1/projects');
    return response.data;
  }

  async createProject(name: string, description?: string) {
    const response = await this.instance.post('/v1/projects', {
      name,
      description,
    });
    return response.data;
  }

  async updateProject(projectId: string, data: any) {
    const response = await this.instance.put(`/v1/projects/${projectId}`, data);
    return response.data;
  }

  async deleteProject(projectId: string) {
    await this.instance.delete(`/v1/projects/${projectId}`);
  }

  // History endpoints
  async getHistory(projectId?: string) {
    const response = await this.instance.get('/v1/history', {
      params: { project_id: projectId },
    });
    return response.data;
  }

  async getHistoryItem(historyId: string) {
    const response = await this.instance.get(`/v1/history/${historyId}`);
    return response.data;
  }
}

export default new ApiService();

// hooks/useAuth.ts
import { useContext, useState, useCallback } from 'react';
import { AuthContext } from '../contexts/AuthContext';
import apiService from '../services/api';

export const useAuth = () => {
  const authContext = useContext(AuthContext);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const login = useCallback(async (email: string, password: string) => {
    try {
      setLoading(true);
      setError(null);
      const response = await apiService.login(email, password);
      localStorage.setItem('token', response.token);
      return response;
    } catch (err: any) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  const signup = useCallback(async (email: string, password: string, name: string) => {
    try {
      setLoading(true);
      setError(null);
      const response = await apiService.signup(email, password, name);
      localStorage.setItem('token', response.token);
      return response;
    } catch (err: any) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  const logout = useCallback(async () => {
    try {
      setLoading(true);
      await apiService.logout();
      localStorage.removeItem('token');
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  return {
    ...authContext,
    login,
    signup,
    logout,
    error,
    loading,
  };
};

// hooks/useAgent.ts
import { useState, useCallback } from 'react';
import apiService from '../services/api';

export const useAgent = () => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<any>(null);

  const generateCode = useCallback(async (prompt: string, language: string) => {
    try {
      setLoading(true);
      setError(null);
      const response = await apiService.generateCode(prompt, language);
      setResult(response);
      return response.code;
    } catch (err: any) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  const analyzeCode = useCallback(async (code: string, language: string) => {
    try {
      setLoading(true);
      setError(null);
      const response = await apiService.analyzeCode(code, language);
      setResult(response);
      return response;
    } catch (err: any) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  const refactorCode = useCallback(async (code: string, language: string) => {
    try {
      setLoading(true);
      setError(null);
      const response = await apiService.refactorCode(code, language);
      setResult(response);
      return response.refactored_code;
    } catch (err: any) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  const generateTests = useCallback(async (code: string, language: string) => {
    try {
      setLoading(true);
      setError(null);
      const response = await apiService.generateTests(code, language);
      setResult(response);
      return response.tests;
    } catch (err: any) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  const generateDocumentation = useCallback(async (code: string, language: string) => {
    try {
      setLoading(true);
      setError(null);
      const response = await apiService.generateDocumentation(code, language);
      setResult(response);
      return response.documentation;
    } catch (err: any) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  return {
    generateCode,
    analyzeCode,
    refactorCode,
    generateTests,
    generateDocumentation,
    loading,
    error,
    result,
  };
};

// hooks/useProjects.ts
import { useState, useCallback, useEffect } from 'react';
import apiService from '../services/api';

export const useProjects = () => {
  const [projects, setProjects] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const getProjects = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await apiService.getProjects();
      setProjects(response.projects || []);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  const createProject = useCallback(async (name: string, description?: string) => {
    try {
      setLoading(true);
      setError(null);
      const response = await apiService.createProject(name, description);
      setProjects([...projects, response]);
      return response;
    } catch (err: any) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, [projects]);

  const deleteProject = useCallback(async (projectId: string) => {
    try {
      setLoading(true);
      setError(null);
      await apiService.deleteProject(projectId);
      setProjects(projects.filter((p) => p.id !== projectId));
    } catch (err: any) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, [projects]);

  useEffect(() => {
    getProjects();
  }, [getProjects]);

  return {
    projects,
    createProject,
    deleteProject,
    getProjects,
    loading,
    error,
  };
};
