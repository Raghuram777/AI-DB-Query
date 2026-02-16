/**
 * Comparison Page - Compare two execution plans
 */

import React, { useState } from 'react';
import { GitCompare, Loader2, AlertCircle } from 'lucide-react';
import SQLEditor from '@/components/SQLEditor';
import ExecutionPlanVisualizer from '@/components/ExecutionPlanVisualizer';
import { useApp } from '@/context/AppContext';
import { apiService } from '@/services/api';
import type { ComparisonResponse } from '@/types';
import { formatCost, formatTime, formatPercent } from '@/lib/utils';

export default function ComparisonPage() {
  const { beginnerMode } = useApp();
  const [originalQuery, setOriginalQuery] = useState('');
  const [optimizedQuery, setOptimizedQuery] = useState('');
  const [isComparing, setIsComparing] = useState(false);
  const [result, setResult] = useState<ComparisonResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleCompare = async () => {
    if (!originalQuery.trim() || !optimizedQuery.trim()) {
      setError('Please enter both queries');
      return;
    }

    setIsComparing(true);
    setError(null);
    try {
      const response = await apiService.comparePlans({
        original_query: originalQuery,
        optimized_query: optimizedQuery,
        analyze: true,
        beginner_mode: beginnerMode,
      });
      setResult(response);
    } catch (err: any) {
      setError(err.message || 'Comparison failed');
    } finally {
      setIsComparing(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-2xl font-bold text-gray-900">Plan Comparison</h2>
        <p className="text-gray-600 mt-1">
          Compare execution plans to see optimization improvements
        </p>
      </div>

      {/* Query Input Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Original Query */}
        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">
            Original Query
          </h3>
          <SQLEditor value={originalQuery} onChange={setOriginalQuery} height="300px" />
        </div>

        {/* Optimized Query */}
        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">
            Optimized Query
          </h3>
          <SQLEditor value={optimizedQuery} onChange={setOptimizedQuery} height="300px" />
        </div>
      </div>

      {/* Compare Button */}
      <div className="flex justify-center">
        <button
          onClick={handleCompare}
          disabled={isComparing}
          className="btn-primary flex items-center space-x-2 px-8 py-3"
        >
          {isComparing ? (
            <>
              <Loader2 className="w-5 h-5 animate-spin" />
              <span>Comparing...</span>
            </>
          ) : (
            <>
              <GitCompare className="w-5 h-5" />
              <span>Compare Plans</span>
            </>
          )}
        </button>
      </div>

      {/* Error */}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 flex items-start space-x-3">
          <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
          <div>
            <h4 className="font-medium text-red-900">Comparison Error</h4>
            <p className="text-sm text-red-700 mt-1">{error}</p>
          </div>
        </div>
      )}

      {/* Results */}
      {result && (
        <div className="space-y-6">
          {/* Metrics Comparison */}
          <div className="card">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">
              📊 Performance Metrics
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {/* Cost Comparison */}
              <div className="text-center">
                <div className="text-sm text-gray-600 mb-2">Total Cost</div>
                <div className="space-y-2">
                  <div className="text-2xl font-bold text-red-600">
                    {formatCost(result.metrics.cost_before)}
                  </div>
                  <div className="text-lg text-gray-400">→</div>
                  <div className="text-2xl font-bold text-green-600">
                    {formatCost(result.metrics.cost_after)}
                  </div>
                  <div className={`text-sm font-semibold ${
                    result.metrics.cost_improvement > 0 ? 'text-green-600' : 'text-red-600'
                  }`}>
                    {result.metrics.cost_improvement > 0 ? '↓' : '↑'} {formatPercent(Math.abs(result.metrics.cost_improvement))}
                  </div>
                </div>
              </div>

              {/* Time Comparison */}
              {result.metrics.time_before && result.metrics.time_after && (
                <div className="text-center">
                  <div className="text-sm text-gray-600 mb-2">Execution Time</div>
                  <div className="space-y-2">
                    <div className="text-2xl font-bold text-red-600">
                      {formatTime(result.metrics.time_before)}
                    </div>
                    <div className="text-lg text-gray-400">→</div>
                    <div className="text-2xl font-bold text-green-600">
                      {formatTime(result.metrics.time_after)}
                    </div>
                    {result.metrics.time_improvement && (
                      <div className={`text-sm font-semibold ${
                        result.metrics.time_improvement > 0 ? 'text-green-600' : 'text-red-600'
                      }`}>
                        {result.metrics.time_improvement > 0 ? '↓' : '↑'} {formatPercent(Math.abs(result.metrics.time_improvement))}
                      </div>
                    )}
                  </div>
                </div>
              )}

              {/* Operations Comparison */}
              <div className="text-center">
                <div className="text-sm text-gray-600 mb-2">Operations</div>
                <div className="space-y-2">
                  <div className="text-2xl font-bold text-red-600">
                    {result.metrics.operations_before}
                  </div>
                  <div className="text-lg text-gray-400">→</div>
                  <div className="text-2xl font-bold text-green-600">
                    {result.metrics.operations_after}
                  </div>
                  <div className="text-sm text-gray-600">
                    {result.metrics.operations_before - result.metrics.operations_after > 0
                      ? `${result.metrics.operations_before - result.metrics.operations_after} fewer`
                      : `${result.metrics.operations_after - result.metrics.operations_before} more`}
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* Improvements */}
          {result.improvements.length > 0 && (
            <div className="card">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">
                ✨ Key Improvements
              </h3>
              <ul className="space-y-2">
                {result.improvements.map((improvement, idx) => (
                  <li key={idx} className="flex items-start space-x-2">
                    <span className="text-green-500 mt-1">✓</span>
                    <span className="text-gray-700">{improvement}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Comparison Text */}
          {result.comparison_text && (
            <div className="card">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">
                📝 Detailed Analysis {beginnerMode && '(Beginner Mode)'}
              </h3>
              <div className="prose max-w-none text-gray-700 whitespace-pre-wrap">
                {result.comparison_text}
              </div>
            </div>
          )}

          {/* Side-by-Side Plans */}
          <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
            <div>
              <h3 className="text-lg font-semibold text-gray-900 mb-4">
                ❌ Original Plan
              </h3>
              <ExecutionPlanVisualizer 
                plan={result.original_plan.root} 
                width={500}
                height={500}
              />
            </div>
            <div>
              <h3 className="text-lg font-semibold text-gray-900 mb-4">
                ✅ Optimized Plan
              </h3>
              <ExecutionPlanVisualizer 
                plan={result.optimized_plan.root} 
                width={500}
                height={500}
              />
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
