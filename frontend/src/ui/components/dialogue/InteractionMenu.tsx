import React, { useState } from 'react';
import { X, HelpCircle, BookOpen, MessageSquare, Lightbulb, Users, Target, Heart, Clock } from 'lucide-react';
import type { InteractionType, InteractionCategory } from '@/types/dialogue';
import { Button } from '@/ui/components/common/Button';

interface InteractionMenuProps {
  mentorId: string;
  relationshipLevel: number;
  onSelect: (interactionType: InteractionType, playerInput: string, extractedData?: Record<string, any>) => void;
  onClose: () => void;
}

const INTERACTION_CATEGORIES: InteractionCategory[] = [
  {
    name: 'Learning',
    interactions: [
      {
        type: 'ask_question',
        label: 'Ask Your Own Question',
        description: 'Ask about philosophy, life, or the mentor\'s experiences',
        example: 'What does virtue mean to you?',
        minRelationshipLevel: 1
      },
      {
        type: 'request_teaching',
        label: 'Request Teaching',
        description: 'Ask to learn about a specific topic or concept',
        example: 'Can you teach me about wu wei?',
        minRelationshipLevel: 1
      },
      {
        type: 'request_clarification',
        label: 'Request Clarification',
        description: 'Ask for a different explanation or more detail',
        example: 'I don\'t understand. Can you explain that differently?',
        minRelationshipLevel: 1
      }
    ]
  },
  {
    name: 'Engagement',
    interactions: [
      {
        type: 'share_experience',
        label: 'Share Personal Experience',
        description: 'Share a personal story or experience',
        example: 'I had an experience where...',
        minRelationshipLevel: 1
      },
      {
        type: 'express_doubt',
        label: 'Express Doubt or Confusion',
        description: 'Share your struggles or uncertainties',
        example: 'I\'m struggling with this concept',
        minRelationshipLevel: 1
      },
      {
        type: 'challenge',
        label: 'Challenge or Disagree',
        description: 'Question or disagree with the mentor\'s view',
        example: 'I don\'t think that\'s right because...',
        minRelationshipLevel: 2
      }
    ]
  },
  {
    name: 'Exploration',
    interactions: [
      {
        type: 'request_story',
        label: 'Request Story or Example',
        description: 'Ask for a story or concrete example',
        example: 'Tell me a story about acceptance',
        minRelationshipLevel: 1
      },
      {
        type: 'compare_perspectives',
        label: 'Compare Perspectives',
        description: 'Compare this mentor\'s view with another\'s',
        example: 'How does this differ from what Kenji taught me?',
        minRelationshipLevel: 3
      },
      {
        type: 'request_multiple_perspectives',
        label: 'View Multiple Perspectives',
        description: 'See how different mentors approach this topic',
        example: 'I want to see multiple perspectives on this',
        minRelationshipLevel: 1
      },
      {
        type: 'request_practice',
        label: 'Request Practice or Exercise',
        description: 'Ask for a practical exercise or meditation',
        example: 'Can we practice Stoic reflection?',
        minRelationshipLevel: 2
      }
    ]
  },
  {
    name: 'Practical',
    interactions: [
      {
        type: 'request_help',
        label: 'Request Help with a Problem',
        description: 'Ask for guidance on a specific situation',
        example: 'I\'m facing a situation where...',
        minRelationshipLevel: 1
      },
      {
        type: 'request_observe',
        label: 'Request to Observe',
        description: 'Ask to watch the mentor do something',
        example: 'Can I watch you meditate?',
        minRelationshipLevel: 2
      }
    ]
  },
  {
    name: 'Social',
    interactions: [
      {
        type: 'express_gratitude',
        label: 'Express Gratitude',
        description: 'Thank the mentor for their guidance',
        example: 'Thank you for helping me understand',
        minRelationshipLevel: 1
      },
      {
        type: 'request_reflection_time',
        label: 'Request Reflection Time',
        description: 'Ask to pause and reflect',
        example: 'I need to think about this',
        minRelationshipLevel: 1
      },
      {
        type: 'change_subject',
        label: 'Change the Subject',
        description: 'Shift to a different topic',
        example: 'Can we talk about something else?',
        minRelationshipLevel: 1
      },
      {
        type: 'request_meet_later',
        label: 'Request to Meet Later',
        description: 'Ask to continue the conversation later',
        example: 'Can we continue this another time?',
        minRelationshipLevel: 1
      }
    ]
  }
];

export function InteractionMenu({ mentorId, relationshipLevel, onSelect, onClose }: InteractionMenuProps) {
  const [selectedInteraction, setSelectedInteraction] = useState<InteractionType | null>(null);
  const [playerInput, setPlayerInput] = useState('');
  const [extractedData, setExtractedData] = useState<Record<string, any>>({});

  const handleInteractionClick = (interaction: InteractionCategory['interactions'][0]) => {
    if (interaction.minRelationshipLevel && relationshipLevel < interaction.minRelationshipLevel) {
      return; // Soft gating - show but indicate it may be limited
    }
    setSelectedInteraction(interaction.type);
    setPlayerInput(interaction.example);
    setExtractedData({});
  };

  const handleSubmit = () => {
    if (selectedInteraction && playerInput.trim()) {
      onSelect(selectedInteraction, playerInput, extractedData);
      onClose();
    }
  };

  const isAvailable = (minLevel?: number) => {
    if (!minLevel) return true;
    return relationshipLevel >= minLevel;
  };

  const getCategoryIcon = (categoryName: string) => {
    switch (categoryName) {
      case 'Learning': return <BookOpen className="w-5 h-5" />;
      case 'Engagement': return <MessageSquare className="w-5 h-5" />;
      case 'Exploration': return <Lightbulb className="w-5 h-5" />;
      case 'Practical': return <Target className="w-5 h-5" />;
      case 'Social': return <Heart className="w-5 h-5" />;
      default: return <HelpCircle className="w-5 h-5" />;
    }
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg shadow-xl w-full max-w-4xl max-h-[90vh] overflow-hidden flex flex-col">
        <div className="flex items-center justify-between p-6 border-b border-gray-200">
          <h2 className="text-2xl font-semibold text-gray-900">Initiate Interaction</h2>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600 transition-colors"
          >
            <X className="w-6 h-6" />
          </button>
        </div>

        <div className="flex-1 overflow-y-auto p-6">
          {!selectedInteraction ? (
            <div className="space-y-6">
              {INTERACTION_CATEGORIES.map((category) => (
                <div key={category.name} className="space-y-3">
                  <div className="flex items-center gap-2 text-lg font-semibold text-gray-800">
                    {getCategoryIcon(category.name)}
                    <span>{category.name}</span>
                  </div>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3 ml-7">
                    {category.interactions.map((interaction) => {
                      const available = isAvailable(interaction.minRelationshipLevel);
                      return (
                        <button
                          key={interaction.type}
                          onClick={() => handleInteractionClick(interaction)}
                          disabled={!available}
                          className={`text-left p-4 rounded-lg border-2 transition-all ${
                            available
                              ? 'border-gray-300 hover:border-gray-700 hover:bg-gray-50 cursor-pointer'
                              : 'border-gray-200 bg-gray-50 opacity-60 cursor-not-allowed'
                          }`}
                          title={
                            !available
                              ? `Requires relationship level ${interaction.minRelationshipLevel} (you are at level ${relationshipLevel})`
                              : undefined
                          }
                        >
                          <div className="font-medium text-gray-900 mb-1">{interaction.label}</div>
                          <div className="text-sm text-gray-600 mb-2">{interaction.description}</div>
                          <div className="text-xs text-gray-500 italic">Example: "{interaction.example}"</div>
                          {!available && (
                            <div className="mt-2 text-xs text-amber-600 flex items-center gap-1">
                              <Clock className="w-3 h-3" />
                              Requires level {interaction.minRelationshipLevel}
                            </div>
                          )}
                        </button>
                      );
                    })}
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="text-lg font-semibold text-gray-900">
                  {INTERACTION_CATEGORIES
                    .flatMap(c => c.interactions)
                    .find(i => i.type === selectedInteraction)?.label}
                </h3>
                <button
                  onClick={() => setSelectedInteraction(null)}
                  className="text-sm text-gray-600 hover:text-gray-900"
                >
                  Change selection
                </button>
              </div>
              <div className="text-sm text-gray-600 mb-4">
                {INTERACTION_CATEGORIES
                  .flatMap(c => c.interactions)
                  .find(i => i.type === selectedInteraction)?.description}
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Your input:
                </label>
                <textarea
                  value={playerInput}
                  onChange={(e) => setPlayerInput(e.target.value)}
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-gray-700 focus:border-transparent"
                  rows={4}
                  placeholder="Enter your question, request, or message..."
                />
                {selectedInteraction === 'explain_concept' && (
                  <div className="mt-3">
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Concept to explain:
                    </label>
                    <input
                      type="text"
                      value={extractedData.concept || ''}
                      onChange={(e) => setExtractedData({ ...extractedData, concept: e.target.value })}
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-gray-700 focus:border-transparent"
                      placeholder="e.g., virtue, wu wei, impermanence"
                    />
                  </div>
                )}
              </div>
            </div>
          )}
        </div>

        {selectedInteraction && (
          <div className="border-t border-gray-200 p-6 flex justify-end gap-3">
            <Button variant="secondary" onClick={onClose}>
              Cancel
            </Button>
            <Button
              onClick={handleSubmit}
              disabled={!playerInput.trim()}
            >
              Initiate Interaction
            </Button>
          </div>
        )}
      </div>
    </div>
  );
}

