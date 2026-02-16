/**
 * API service for communicating with the FastAPI backend
 */

import axios, { AxiosInstance, AxiosError } from 'axios';
import type {
  QueryAnalysisResponse,
  ComparisonResponse,
  LearningConcept,
  DatabaseConfig,
} from '@/types';

// Create axios instance with base configuration
const createApiClient = (): AxiosInstance => {
  const client = axios.create({
    baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1',
    timeout: 30000,
    headers: {
      'Content-Type': 'application/json',
    },
  });

  // Request interceptor
  client.interceptors.request.use(
    (config) => {
      console.log(`[API] ${config.method?.toUpperCase()} ${config.url}`);
      return config;
    },
    (error) => Promise.reject(error)
  );

  // Response interceptor
  client.interceptors.response.use(
    (response) => response,
    (error: AxiosError) => {
      const message = error.response?.data?.detail || error.message;
      console.error('[API Error]', message);
      throw new Error(message);
    }
  );

  return client;
};

const api = createApiClient();

// API Methods
export const apiService = {
  /**
   * Health check
   */
  async healthCheck() {
    const response = await api.get('/health');
    return response.data;
  },

  /**
   * Analyze SQL query
   */
  async analyzeQuery(data: {
    query: string;
    analyze?: boolean;
    beginner_mode?: boolean;
    use_cache?: boolean;
  }): Promise<QueryAnalysisResponse> {
    const response = await api.post('/query/analyze', {
      query: data.query,
      analyze: data.analyze ?? true,
      beginner_mode: data.beginner_mode ?? false,
      use_cache: data.use_cache ?? true,
    });
    return response.data;
  },

  /**
   * Validate SQL query without full analysis
   */
  async validateQuery(query: string) {
    const response = await api.get('/query/validate', {
      params: { query },
    });
    return response.data;
  },

  /**
   * Compare two execution plans
   */
  async comparePlans(data: {
    original_query: string;
    optimized_query: string;
    analyze?: boolean;
    beginner_mode?: boolean;
  }): Promise<ComparisonResponse> {
    const response = await api.post('/comparison/compare', {
      original_query: data.original_query,
      optimized_query: data.optimized_query,
      analyze: data.analyze ?? true,
      beginner_mode: data.beginner_mode ?? false,
    });
    return response.data;
  },

  /**
   * Get all learning concepts
   */
  async getAllConcepts(): Promise<string[]> {
    const response = await api.get('/learning/concepts');
    return response.data;
  },

  /**
   * Get specific concept explanation
   */
  async getConcept(
    conceptName: string,
    detailLevel: 'simple' | 'detailed' = 'simple'
  ): Promise<LearningConcept> {
    const response = await api.get(`/learning/concept/${conceptName}`, {
      params: { detail_level: detailLevel },
    });
    return response.data;
  },

  /**
   * Search concepts
   */
  async searchConcepts(query: string, limit: number = 10) {
    const response = await api.get('/learning/search', {
      params: { query, limit },
    });
    return response.data;
  },

  /**
   * Get learning tips
   */
  async getLearningTips(nodeType?: string) {
    const response = await api.get('/learning/tips', {
      params: nodeType ? { node_type: nodeType } : {},
    });
    return response.data;
  },

  /**
   * Get full glossary
   */
  async getGlossary() {
    const response = await api.get('/learning/glossary');
    return response.data;
  },
};

export default apiService;
