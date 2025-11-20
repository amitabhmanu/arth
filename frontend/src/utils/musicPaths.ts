/**
 * Utility functions for generating session-specific music paths
 */

/**
 * Get the path to a music track for a specific session
 * 
 * @param sessionId - The session ID
 * @param trackName - The name of the track (e.g., "menu-theme", "mountain-monasteries")
 * @returns The path to the music file
 */
export function getMusicPath(sessionId: string, trackName: string): string {
  return `/api/v1/music/${sessionId}/${trackName}.wav`;
}

/**
 * Get all music track names
 */
export const TRACK_NAMES = [
  "menu-theme",
  "mountain-monasteries",
  "coastal-cities",
  "open-grasslands",
  "desert-communities",
  "forest-sanctuaries",
  "ancient-libraries",
  "dialogue-theme",
  "reflection-theme",
  "synthesis-theme",
  "crisis-theme",
] as const;

/**
 * Check if a music file exists (async)
 * 
 * @param sessionId - The session ID
 * @param trackName - The name of the track
 * @returns Promise that resolves to true if file exists, false otherwise
 */
export async function checkMusicExists(sessionId: string, trackName: string): Promise<boolean> {
  try {
    const path = getMusicPath(sessionId, trackName);
    const response = await fetch(path, { method: 'HEAD' });
    return response.ok;
  } catch {
    return false;
  }
}

/**
 * Get the default static music path (fallback)
 * 
 * @param trackName - The name of the track
 * @returns The path to the default static music file
 */
export function getDefaultMusicPath(trackName: string): string {
  return `/music/${trackName}.mp3`;
}

