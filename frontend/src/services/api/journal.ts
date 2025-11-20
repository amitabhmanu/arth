import { apiClient } from './client';
import { retryWithBackoff, RETRY_CONFIG } from '@/utils/retry';
import type { JournalEntry, ReflectionPrompt } from '@/types/journal';

export type CreateEntryRequest = {
  entry_type: string;
  title: string;
  content: string;
  metadata?: Record<string, any>;
  tags?: string[];
  category?: string;
};

export type UpdateEntryRequest = {
  title?: string;
  content?: string;
  tags?: string[];
  category?: string;
};

export type GenerateAutoEntryRequest = {
  trigger: string;
  context: Record<string, any>;
};

export type CreateReflectionPromptRequest = {
  prompt_text: string;
  journal_entry_id?: string;
};

export type AnswerReflectionPromptRequest = {
  player_response: string;
};

export const journalApi = {
  async getEntries(
    sessionId: string,
    params?: {
      entry_type?: string;
      category?: string;
      tags?: string;
      search?: string;
      limit?: number;
      offset?: number;
    }
  ): Promise<{ entries: JournalEntry[]; total: number }> {
    return retryWithBackoff(
      async () => {
        const response = await apiClient.instance.get<{ entries: JournalEntry[]; total: number }>(
          `/journal/${sessionId}/entries`,
          { params }
        );
        return response.data;
      },
      RETRY_CONFIG.journal.maxRetries,
      RETRY_CONFIG.journal.initialDelay
    );
  },

  async createEntry(sessionId: string, request: CreateEntryRequest): Promise<JournalEntry> {
    return retryWithBackoff(
      async () => {
        const response = await apiClient.instance.post<JournalEntry>(
          `/journal/${sessionId}/entries`,
          request
        );
        return response.data;
      },
      RETRY_CONFIG.journal.maxRetries,
      RETRY_CONFIG.journal.initialDelay
    );
  },

  async getEntry(sessionId: string, entryId: string): Promise<JournalEntry> {
    const response = await apiClient.instance.get<JournalEntry>(
      `/journal/${sessionId}/entries/${entryId}`
    );
    return response.data;
  },

  async updateEntry(
    sessionId: string,
    entryId: string,
    request: UpdateEntryRequest
  ): Promise<JournalEntry> {
    const response = await apiClient.instance.put<JournalEntry>(
      `/journal/${sessionId}/entries/${entryId}`,
      request
    );
    return response.data;
  },

  async deleteEntry(sessionId: string, entryId: string): Promise<void> {
    await apiClient.instance.delete(`/journal/${sessionId}/entries/${entryId}`);
  },

  async generateAutoEntry(
    sessionId: string,
    request: GenerateAutoEntryRequest
  ): Promise<JournalEntry> {
    const response = await apiClient.instance.post<JournalEntry>(
      `/journal/${sessionId}/auto-entry`,
      request
    );
    return response.data;
  },

  async getReflectionPrompts(
    sessionId: string,
    params?: {
      answered?: boolean;
      limit?: number;
      offset?: number;
    }
  ): Promise<{ prompts: ReflectionPrompt[] }> {
    const response = await apiClient.instance.get<{ prompts: ReflectionPrompt[] }>(
      `/journal/${sessionId}/reflection-prompts`,
      { params }
    );
    return response.data;
  },

  async createReflectionPrompt(
    sessionId: string,
    request: CreateReflectionPromptRequest
  ): Promise<ReflectionPrompt> {
    const response = await apiClient.instance.post<ReflectionPrompt>(
      `/journal/${sessionId}/reflection-prompts`,
      request
    );
    return response.data;
  },

  async answerReflectionPrompt(
    sessionId: string,
    promptId: string,
    request: AnswerReflectionPromptRequest
  ): Promise<ReflectionPrompt> {
    const response = await apiClient.instance.post<ReflectionPrompt>(
      `/journal/${sessionId}/reflection-prompts/${promptId}/answer`,
      request
    );
    return response.data;
  }
};

