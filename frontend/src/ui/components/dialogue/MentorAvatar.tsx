import React from 'react';

interface MentorAvatarProps {
  mentorId: string | null;
}

export function MentorAvatar({ mentorId }: MentorAvatarProps) {
  const mentorInfo = {
    marcus: {
      name: 'Marcus',
      title: 'The Stoic Elder',
      description: 'Lost everything, found peace',
      color: 'bg-gray-700',
    },
    kenji: {
      name: 'Kenji',
      title: 'The Zen Master',
      description: 'Embraces impermanence, finds stillness',
      color: 'bg-blue-600',
    },
    sage: {
      name: 'Sage',
      title: 'The Existential Guide',
      description: 'Creates meaning through authentic choice',
      color: 'bg-purple-600',
    },
  };

  if (!mentorId) {
    return (
      <div className="text-center">
        <div className="w-32 h-32 bg-gray-300 rounded-full mx-auto mb-4 flex items-center justify-center text-gray-500 text-4xl font-bold">
          ?
        </div>
        <h3 className="text-xl font-semibold text-gray-900 mb-1">Select a Mentor</h3>
      </div>
    );
  }

  const mentor = mentorInfo[mentorId as keyof typeof mentorInfo] || {
    name: mentorId || 'Unknown',
    title: 'Mentor',
    description: '',
    color: 'bg-gray-500',
  };

  return (
    <div className="text-center">
      <div className={`w-32 h-32 ${mentor.color} rounded-full mx-auto mb-4 flex items-center justify-center text-white text-4xl font-bold`}>
        {mentor.name.charAt(0)}
      </div>
      <h3 className="text-xl font-semibold text-gray-900 mb-1">{mentor.name}</h3>
      <p className="text-sm text-gray-600 mb-2">{mentor.title}</p>
      <p className="text-xs text-gray-500 italic">{mentor.description}</p>
    </div>
  );
}

