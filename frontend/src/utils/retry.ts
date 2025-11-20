/**
 * Retry a function with exponential backoff
 * @param fn Function to retry
 * @param maxRetries Maximum number of retries
 * @param initialDelay Initial delay in milliseconds
 * @returns Promise that resolves with the function result or rejects after max retries
 */
export async function retryWithBackoff<T>(
  fn: () => Promise<T>,
  maxRetries: number = 3,
  initialDelay: number = 1000
): Promise<T> {
  let lastError: Error | null = null;
  
  for (let attempt = 0; attempt <= maxRetries; attempt++) {
    try {
      return await fn();
    } catch (error: any) {
      lastError = error;
      
      // Don't retry on 4xx errors (client errors)
      if (error?.response?.status >= 400 && error?.response?.status < 500) {
        throw error;
      }
      
      // Don't retry on last attempt
      if (attempt === maxRetries) {
        break;
      }
      
      // Calculate delay with exponential backoff
      const delay = initialDelay * Math.pow(2, attempt);
      await new Promise(resolve => setTimeout(resolve, delay));
    }
  }
  
  throw lastError || new Error('Retry failed');
}

/**
 * Retry configuration for different API operations
 */
export const RETRY_CONFIG = {
  journal: { maxRetries: 3, initialDelay: 500 },
  insights: { maxRetries: 2, initialDelay: 1000 },
  synthesis: { maxRetries: 2, initialDelay: 1000 },
  reasoning: { maxRetries: 2, initialDelay: 1000 },
  patterns: { maxRetries: 2, initialDelay: 1000 },
  default: { maxRetries: 3, initialDelay: 1000 }
} as const;

