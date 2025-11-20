import type { DialogueMessage } from '@/types/dialogue';

/**
 * Extract topic/question from conversation history.
 * Looks for the last player question or extracts from recent conversation context.
 */
export function extractTopicFromConversation(
  conversationHistory: DialogueMessage[]
): string | null {
  if (!conversationHistory || conversationHistory.length === 0) {
    return null;
  }

  // Look for the last player question (most recent player input with a question mark)
  for (let i = conversationHistory.length - 1; i >= 0; i--) {
    const msg = conversationHistory[i];
    if (msg.playerInput) {
      const playerInput = msg.playerInput.trim();
      // Check if it's a question
      if (playerInput.includes('?')) {
        return playerInput;
      }
      // Check for question words
      const questionWords = ['what', 'why', 'how', 'when', 'where', 'who', 'which', 'can', 'should', 'would', 'could'];
      const lowerInput = playerInput.toLowerCase();
      if (questionWords.some(word => lowerInput.startsWith(word))) {
        return playerInput;
      }
    }
  }

  // Fallback: look for last mentor message that might be responding to a question
  // Check if the last mentor message contains quoted text (might be referencing a question)
  const lastMessage = conversationHistory[conversationHistory.length - 1];
  if (lastMessage?.mentorMessage) {
    const mentorMsg = lastMessage.mentorMessage;
    // Look for quoted text
    if (mentorMsg.includes('"')) {
      const parts = mentorMsg.split('"');
      if (parts.length > 1) {
        // Return the first quoted section (likely the question being referenced)
        return parts[1].trim();
      }
    }
  }

  // Last resort: use the last player input if available
  for (let i = conversationHistory.length - 1; i >= 0; i--) {
    if (conversationHistory[i].playerInput) {
      return conversationHistory[i].playerInput.trim();
    }
  }

  return null;
}

