import React from 'react';
import type { DialogueMessage } from '@/types/dialogue';

interface DialogueHistoryProps {
  messages: DialogueMessage[];
}

export function DialogueHistory({ messages }: DialogueHistoryProps) {
  if (messages.length === 0) {
    return (
      <div className="text-center text-gray-500 py-8">
        <p>No messages yet. Start the conversation to begin.</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {messages.map((message) => (
        <div key={message.id} className="space-y-3">
          {message.mentorMessage && (
            <div className="bg-gray-100 rounded-lg p-4 max-w-3xl">
              <p className="text-gray-900 whitespace-pre-wrap">
                {message.mentorMessage.split(/\*\*(.*?)\*\*/g).map((part, index) => 
                  index % 2 === 1 ? (
                    <strong key={index}>{part}</strong>
                  ) : (
                    <span key={index}>{part}</span>
                  )
                )}
              </p>
            </div>
          )}
          {message.playerInput && (
            <div className="bg-gray-700 text-white rounded-lg p-4 max-w-3xl ml-auto">
              <p className="whitespace-pre-wrap">{message.playerInput}</p>
            </div>
          )}
        </div>
      ))}
    </div>
  );
}

