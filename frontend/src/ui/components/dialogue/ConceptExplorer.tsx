import React, { useState } from 'react';
import { Search, BookOpen, Sparkles } from 'lucide-react';
import type { ComplexityLevel } from '@/types/dialogue';
import { Button } from '@/ui/components/common/Button';
import { dialogueApi } from '@/services/api/dialogue';

interface ConceptExplorerProps {
  sessionId: string;
  mentorId: string;
  onExplainConcept: (concept: string, complexityLevel?: ComplexityLevel) => void;
}

const COMMON_CONCEPTS = [
  'virtue', 'wisdom', 'justice', 'courage', 'temperance',
  'wu wei', 'dao', 'yin yang', 'impermanence', 'suffering',
  'authenticity', 'freedom', 'responsibility', 'meaning', 'existence',
  'stoicism', 'epicureanism', 'nihilism', 'existentialism', 'buddhism',
  'meditation', 'reflection', 'acceptance', 'detachment', 'enlightenment'
];

export function ConceptExplorer({ sessionId, mentorId, onExplainConcept }: ConceptExplorerProps) {
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedComplexity, setSelectedComplexity] = useState<ComplexityLevel | 'auto'>('auto');
  const [isSearching, setIsSearching] = useState(false);

  const handleConceptClick = async (concept: string) => {
    const complexity = selectedComplexity === 'auto' ? undefined : selectedComplexity;
    onExplainConcept(concept, complexity);
  };

  const handleSearch = async () => {
    if (!searchQuery.trim()) return;
    
    setIsSearching(true);
    try {
      const complexity = selectedComplexity === 'auto' ? undefined : selectedComplexity;
      onExplainConcept(searchQuery.trim(), complexity);
      setSearchQuery('');
    } catch (err) {
      console.error('Failed to explain concept:', err);
    } finally {
      setIsSearching(false);
    }
  };

  const filteredConcepts = COMMON_CONCEPTS.filter(concept =>
    concept.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="space-y-4">
      <div className="flex items-center gap-3">
        <div className="flex-1 relative">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
            placeholder="Search for a concept..."
            className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-gray-700 focus:border-transparent"
          />
        </div>
        <select
          value={selectedComplexity}
          onChange={(e) => setSelectedComplexity(e.target.value as ComplexityLevel | 'auto')}
          className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-gray-700 focus:border-transparent"
        >
          <option value="auto">Auto</option>
          <option value="beginner">Beginner</option>
          <option value="intermediate">Intermediate</option>
          <option value="advanced">Advanced</option>
        </select>
        <Button
          onClick={handleSearch}
          disabled={!searchQuery.trim() || isSearching}
        >
          {isSearching ? 'Searching...' : 'Explain'}
        </Button>
      </div>

      <div className="border-t border-gray-200 pt-4">
        <div className="flex items-center gap-2 mb-3">
          <BookOpen className="w-5 h-5 text-gray-600" />
          <h3 className="text-sm font-semibold text-gray-700">Common Concepts</h3>
        </div>
        <div className="grid grid-cols-2 md:grid-cols-3 gap-2">
          {filteredConcepts.map((concept) => (
            <button
              key={concept}
              onClick={() => handleConceptClick(concept)}
              className="text-left px-3 py-2 bg-white border border-gray-300 rounded-md hover:border-gray-700 hover:bg-gray-50 transition-colors text-sm"
            >
              <div className="flex items-center gap-2">
                <Sparkles className="w-4 h-4 text-gray-400" />
                <span className="font-medium text-gray-700 capitalize">{concept}</span>
              </div>
            </button>
          ))}
        </div>
        {filteredConcepts.length === 0 && searchQuery && (
          <div className="text-center py-8 text-gray-500">
            <p>No concepts found matching "{searchQuery}"</p>
            <p className="text-sm mt-2">Try searching for a different concept or use the search above</p>
          </div>
        )}
      </div>
    </div>
  );
}

