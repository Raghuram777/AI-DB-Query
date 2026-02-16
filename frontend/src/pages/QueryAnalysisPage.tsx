/**
 * Query Analysis Page - Main analysis interface
 */

import React, { useState } from 'react';
import { Play, Loader2, AlertCircle, CheckCircle, Copy, Download } from 'lucide-react';
import SQLEditor from '@/components/SQLEditor';
import ExecutionPlanVisualizer from '@/components/ExecutionPlanVisualizer';
import { useApp } from '@/context/AppContext';
import { apiService } from '@/services/api';
import type { QueryAnalysisResponse } from '@/types';
import { formatCost, formatTime, getSeverityColor, copyToClipboard, downloadAsFile } from '@/lib/utils';

const SAMPLE_QUERY = `SELECT *
FROM users u
JOIN orders o ON u.id = o.user_id
WHERE o.status = 'completed';`;

export default function QueryAnalysisPage() {
  const { beginnerMode } = useApp();
  const [query, setQuery] = useState(SAMPLE_QUERY);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [result, setResult] = useState<QueryAnalysisResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleAnalyze = async () => {
    if (!query.trim()) {
      setError('Please enter a SQL query');
      return;
    }

    setIsAnalyzing(true);
    setError(null);
    try {
      const response = await apiService.analyzeQuery({
        query,
        analyze: true,
        beginner_mode: beginnerMode,
      });
      setResult(response);
    } catch (err: any) {
      setError(err.message || 'Analysis failed');
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleCopy = (text: string) => {
    copyToClipboard(text);
  };

  const handleDownload = () => {
    if (result) {
      const content = JSON.stringify(result, null, 2);
      downloadAsFile(content, `query-analysis-${Date.now()}.json`);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-2xl font-bold text-gray-900">Query Analysis</h2>
        <p className="text-gray-600 mt-1">
          Analyze your SQL queries and get AI-powered optimization suggestions
        </p>
      </div>

      {/* SQL Editor */}
      <div className="card">
        <div className="mb-4 flex items-center justify-between">
          <h3 className="text-lg font-semibold text-gray-900">SQL Query</h3>
          <div className="flex items-center space-x-2">
            <button
              onClick={() => setQuery(SAMPLE_QUERY)}
              className="text-sm text-primary-600 hover:text-primary-700"
            >
              Load Sample
            </button>
          </div>
        </div>
        <SQLEditor value={query} onChange={setQuery} height="250px" />
        <div className="mt-4 flex items-center justify-between">
          <div className="text-sm text-gray-600">
            {query.length} characters • {query.split('\n').length} lines
          </div>
          <button
            onClick={handleAnalyze}
            disabled={isAnalyzing}
            className="btn-primary flex items-center space-x-2"
          >
            {isAnalyzing ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                <span>Analyzing...</span>
              </>
            ) : (
              <>
                <Play className="w-4 h-4" />
                <span>Analyze Query</span>
              </>
            )}
          </button>
        </div>
      </div>

      {/* Error Display */}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 flex items-start space-x-3">
          <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
          <div>
            <h4 className="font-medium text-red-900">Analysis Error</h4>
            <p className="text-sm text-red-700 mt-1">{error}</p>
          </div>
        </div>
      )}

      {/* Results */}
      {result && (
        <div className="space-y-6">
          {/* Validation Status */}
          {result.is_valid ? (
            <div className="bg-green-50 border border-green-200 rounded-lg p-4 flex items-start space-x-3">
              <CheckCircle className="w-5 h-5 text-green-600 flex-shrink-0" />
              <div className="flex-1">
                <h4 className="font-medium text-green-900">Query Valid</h4>
                <p className="text-sm text-green-700 mt-1">
                  Complexity: <span className="font-semibold">{result.complexity}</span> • 
                  Tables: {result.tables.join(', ') || 'None'}
                </p>
              </div>
              <button
                onClick={handleDownload}
                className="p-2 text-green-600 hover:bg-green-100 rounded-lg"
                title="Download results"
              >
                <Download className="w-4 h-4" />
              </button>
            </div>
          ) : (
            <div className="bg-red-50 border border-red-200 rounded-lg p-4">
              <h4 className="font-medium text-red-900">Invalid Query</h4>
              <p className="text-sm text-red-700 mt-1">{result.validation_message}</p>
            </div>
          )}

          {/* AI Explanation */}
          {result.ai_explanation && (
            <div className="card">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">
                🤖 AI Explanation {beginnerMode && '(Beginner Mode)'}
              </h3>
              <div className="space-y-4">
                <div>
                  <h4 className="font-medium text-gray-900 mb-2">Overview</h4>
                  <p className="text-gray-700">{result.ai_explanation.overview}</p>
                </div>
                <div>
                  <h4 className="font-medium text-gray-900 mb-2">Execution Flow</h4>
                  <p className="text-gray-700">{result.ai_explanation.execution_flow}</p>
                </div>
                {result.ai_explanation.key_operations.length > 0 && (
                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">Key Operations</h4>
                    <ul className="list-disc list-inside space-y-1">
                      {result.ai_explanation.key_operations.map((op, idx) => (
                        <li key={idx} className="text-gray-700">{op}</li>
                      ))}
                    </ul>
                  </div>
                )}
                {result.ai_explanation.performance_insights.length > 0 && (
                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">Performance Insights</h4>
                    <ul className="space-y-2">
                      {result.ai_explanation.performance_insights.map((insight, idx) => (
                        <li key={idx} className="flex items-start space-x-2">
                          <span className="text-yellow-500 mt-0.5">⚡</span>
                          <span className="text-gray-700">{insight}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Execution Plan */}
          {result.execution_plan && (
            <>
              {/* Metrics */}
              <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                <div className="card">
                  <div className="text-sm text-gray-600">Total Cost</div>
                  <div className="text-2xl font-bold text-gray-900 mt-1">
                    {formatCost(result.execution_plan.total_cost)}
                  </div>
                </div>
                {result.execution_plan.execution_time && (
                  <div className="card">
                    <div className="text-sm text-gray-600">Execution Time</div>
                    <div className="text-2xl font-bold text-gray-900 mt-1">
                      {formatTime(result.execution_plan.execution_time)}
                    </div>
                  </div>
                )}
                {result.execution_plan.total_rows && (
                  <div className="card">
                    <div className="text-sm text-gray-600">Total Rows</div>
                    <div className="text-2xl font-bold text-gray-900 mt-1">
                      {result.execution_plan.total_rows.toLocaleString()}
                    </div>
                  </div>
                )}
                {result.execution_plan.planning_time && (
                  <div className="card">
                    <div className="text-sm text-gray-600">Planning Time</div>
                    <div className="text-2xl font-bold text-gray-900 mt-1">
                      {formatTime(result.execution_plan.planning_time)}
                    </div>
                  </div>
                )}
              </div>

              {/* Visualization */}
              <ExecutionPlanVisualizer plan={result.execution_plan.root} />
            </>
          )}

          {/* Anti-Patterns */}
          {result.optimization?.anti_patterns && result.optimization.anti_patterns.length > 0 && (
            <div className="card">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">
                ⚠️ Anti-Patterns Detected ({result.optimization.anti_patterns.length})
              </h3>
              <div className="space-y-4">
                {result.optimization.anti_patterns.map((pattern, idx) => (
                  <div
                    key={idx}
                    className={`p-4 rounded-lg border ${getSeverityColor(pattern.severity)}`}
                  >
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <div className="flex items-center space-x-2">
                          <span className={`px-2 py-1 rounded text-xs font-semibold`}>
                            {pattern.severity.toUpperCase()}
                          </span>
                          <h4 className="font-semibold">{pattern.pattern_type}</h4>
                        </div>
                        <p className="text-sm mt-2">{pattern.description}</p>
                        <div className="mt-3 bg-white/50 p-3 rounded">
                          <p className="text-sm font-medium">💡 Recommendation:</p>
                          <p className="text-sm mt-1">{pattern.recommendation}</p>
                        </div>
                        <p className="text-sm text-gray-600 mt-2">
                          <span className="font-medium">Impact:</span> {pattern.impact}
                        </p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Index Recommendations */}
          {result.optimization?.index_recommendations && result.optimization.index_recommendations.length > 0 && (
            <div className="card">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">
                🎯 Index Recommendations ({result.optimization.index_recommendations.length})
              </h3>
              <div className="space-y-4">
                {result.optimization.index_recommendations.map((rec, idx) => (
                  <div key={idx} className="border border-gray-200 rounded-lg p-4">
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <div className="flex items-center space-x-2">
                          <span className={`px-2 py-1 rounded text-xs font-semibold ${getSeverityColor(rec.priority)}`}>
                            {rec.priority.toUpperCase()} PRIORITY
                          </span>
                          <h4 className="font-semibold">
                            {rec.table} ({rec.columns.join(', ')})
                          </h4>
                        </div>
                        <p className="text-sm text-gray-700 mt-2">{rec.reason}</p>
                        <div className="mt-3 bg-gray-50 p-3 rounded font-mono text-sm">
                          {rec.ddl}
                          <button
                            onClick={() => handleCopy(rec.ddl)}
                            className="ml-2 text-primary-600 hover:text-primary-700"
                          >
                            <Copy className="w-4 h-4 inline" />
                          </button>
                        </div>
                        <p className="text-sm text-green-600 mt-2">
                          <span className="font-medium">Benefit:</span> {rec.estimated_benefit}
                        </p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Query Rewrites */}
          {result.optimization?.query_rewrites && result.optimization.query_rewrites.length > 0 && (
            <div className="card">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">
                ✏️ Query Rewrite Suggestions ({result.optimization.query_rewrites.length})
              </h3>
              <div className="space-y-4">
                {result.optimization.query_rewrites.map((rewrite, idx) => (
                  <div key={idx} className="border border-gray-200 rounded-lg p-4">
                    <p className="text-sm text-gray-700 mb-3">{rewrite.reason}</p>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      <div>
                        <div className="text-xs font-semibold text-red-600 mb-2">❌ Original</div>
                        <div className="bg-red-50 p-3 rounded font-mono text-sm">
                          {rewrite.original}
                        </div>
                      </div>
                      <div>
                        <div className="text-xs font-semibold text-green-600 mb-2">✅ Suggested</div>
                        <div className="bg-green-50 p-3 rounded font-mono text-sm">
                          {rewrite.rewritten}
                          <button
                            onClick={() => handleCopy(rewrite.rewritten)}
                            className="ml-2 text-primary-600 hover:text-primary-700"
                          >
                            <Copy className="w-4 h-4 inline" />
                          </button>
                        </div>
                      </div>
                    </div>
                    <p className="text-sm text-green-600 mt-3">
                      <span className="font-medium">Benefit:</span> {rewrite.benefit}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* General Recommendations */}
          {result.optimization?.general_recommendations && result.optimization.general_recommendations.length > 0 && (
            <div className="card">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">
                💡 General Recommendations
              </h3>
              <ul className="space-y-2">
                {result.optimization.general_recommendations.map((rec, idx) => (
                  <li key={idx} className="flex items-start space-x-2">
                    <span className="text-primary-500 mt-1">•</span>
                    <span className="text-gray-700">{rec}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
