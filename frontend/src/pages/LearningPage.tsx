/**
 * Learning Center Page - Educational resources
 */

import React, { useState, useEffect } from 'react';
import { Search, BookOpen, Lightbulb, AlertCircle } from 'lucide-react';
import { apiService } from '@/services/api';
import type { LearningConcept } from '@/types';

export default function LearningPage() {
  const [concepts, setConcepts] = useState<string[]>([]);
  const [selectedConcept, setSelectedConcept] = useState<LearningConcept | null>(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [detailLevel, setDetailLevel] = useState<'simple' | 'detailed'>('simple');
  const [tips, setTips] = useState<string[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Load all concepts on mount
  useEffect(() => {
    loadConcepts();
    loadTips();
  }, []);

  const loadConcepts = async () => {
    try {
      const data = await apiService.getAllConcepts();
      setConcepts(data);
    } catch (err: any) {
      setError('Failed to load concepts');
    }
  };

  const loadTips = async () => {
    try {
      const data = await apiService.getLearningTips();
      setTips(data.tips);
    } catch (err) {
      // Tips are optional
    }
  };

  const loadConcept = async (conceptName: string) => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await apiService.getConcept(conceptName, detailLevel);
      setSelectedConcept(data);
    } catch (err: any) {
      setError(err.message || 'Failed to load concept');
    } finally {
      setIsLoading(false);
    }
  };

  const handleSearch = async () => {
    if (!searchQuery.trim()) return;
    
    try {
      const results = await apiService.searchConcepts(searchQuery);
      if (results.length > 0) {
        loadConcept(results[0].concept);
      }
    } catch (err: any) {
      setError('Search failed');
    }
  };

  const filteredConcepts = concepts.filter((concept) =>
    concept.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-2xl font-bold text-gray-900">Learning Center</h2>
        <p className="text-gray-600 mt-1">
          Learn about database concepts and query optimization
        </p>
      </div>

      {/* Search */}
      <div className="card">
        <div className="flex items-center space-x-4">
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
              placeholder="Search for a concept..."
              className="input-field pl-10"
            />
          </div>
          <div className="flex items-center space-x-2">
            <button
              onClick={() => setDetailLevel('simple')}
              className={`px-4 py-2 rounded-lg transition-colors ${
                detailLevel === 'simple'
                  ? 'bg-primary-600 text-white'
                  : 'bg-gray-200 text-gray-700'
              }`}
            >
              Simple
            </button>
            <button
              onClick={() => setDetailLevel('detailed')}
              className={`px-4 py-2 rounded-lg transition-colors ${
                detailLevel === 'detailed'
                  ? 'bg-primary-600 text-white'
                  : 'bg-gray-200 text-gray-700'
              }`}
            >
              Detailed
            </button>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Concepts List */}
        <div className="card lg:col-span-1">
          <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center space-x-2">
            <BookOpen className="w-5 h-5" />
            <span>Concepts</span>
          </h3>
          <div className="space-y-2 max-h-[600px] overflow-y-auto">
            {filteredConcepts.map((concept) => (
              <button
                key={concept}
                onClick={() => loadConcept(concept)}
                className={`w-full text-left px-4 py-2 rounded-lg transition-colors ${
                  selectedConcept?.concept === concept
                    ? 'bg-primary-50 text-primary-700 font-medium'
                    : 'hover:bg-gray-100 text-gray-700'
                }`}
              >
                {concept}
              </button>
            ))}
          </div>
        </div>

        {/* Concept Details */}
        <div className="lg:col-span-2 space-y-6">
          {error && (
            <div className="bg-red-50 border border-red-200 rounded-lg p-4 flex items-start space-x-3">
              <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
              <div>
                <h4 className="font-medium text-red-900">Error</h4>
                <p className="text-sm text-red-700 mt-1">{error}</p>
              </div>
            </div>
          )}

          {isLoading ? (
            <div className="card text-center py-12">
              <div className="animate-spin w-8 h-8 border-4 border-primary-600 border-t-transparent rounded-full mx-auto"></div>
              <p className="text-gray-600 mt-4">Loading concept...</p>
            </div>
          ) : selectedConcept ? (
            <div className="card">
              <h3 className="text-2xl font-bold text-gray-900 mb-4">
                {selectedConcept.concept}
              </h3>
              
              <div className="space-y-4">
                <div>
                  <h4 className="font-semibold text-gray-900 mb-2">Explanation</h4>
                  <p className="text-gray-700">{selectedConcept.simple_explanation}</p>
                </div>

                {detailLevel === 'detailed' && selectedConcept.detailed_explanation && (
                  <div>
                    <h4 className="font-semibold text-gray-900 mb-2">Detailed Explanation</h4>
                    <p className="text-gray-700">{selectedConcept.detailed_explanation}</p>
                  </div>
                )}

                {selectedConcept.example && (
                  <div>
                    <h4 className="font-semibold text-gray-900 mb-2">Example</h4>
                    <div className="bg-gray-50 p-4 rounded-lg font-mono text-sm">
                      {selectedConcept.example}
                    </div>
                  </div>
                )}

                {selectedConcept.related_concepts.length > 0 && (
                  <div>
                    <h4 className="font-semibold text-gray-900 mb-2">Related Concepts</h4>
                    <div className="flex flex-wrap gap-2">
                      {selectedConcept.related_concepts.map((related) => (
                        <button
                          key={related}
                          onClick={() => loadConcept(related)}
                          className="px-3 py-1 bg-primary-50 text-primary-700 rounded-full text-sm hover:bg-primary-100"
                        >
                          {related}
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          ) : (
            <div className="card text-center py-12">
              <BookOpen className="w-16 h-16 text-gray-400 mx-auto mb-4" />
              <p className="text-gray-600">Select a concept to learn more</p>
            </div>
          )}

          {/* Learning Tips */}
          {tips.length > 0 && (
            <div className="card">
              <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center space-x-2">
                <Lightbulb className="w-5 h-5 text-yellow-500" />
                <span>Learning Tips</span>
              </h3>
              <ul className="space-y-3">
                {tips.map((tip, idx) => (
                  <li key={idx} className="flex items-start space-x-2">
                    <span className="text-primary-500 mt-1">💡</span>
                    <span className="text-gray-700">{tip}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
