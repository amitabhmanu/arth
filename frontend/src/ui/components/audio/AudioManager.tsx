import React, { useMemo } from 'react';
import { useLocation } from 'react-router-dom';
import { MusicPlayer } from './MusicPlayer';
import { useRegionStore } from '@/store/regionStore';
import { useGameStore } from '@/store/gameStore';
import { getMusicPath, getDefaultMusicPath } from '@/utils/musicPaths';

// Default static music track mapping (fallback)
const DEFAULT_MUSIC_TRACKS: Record<string, string> = {
  // Menu/UI
  menu: '/music/menu-theme.mp3',
  
  // Regions
  mountain_monasteries: '/music/mountain-monasteries.mp3',
  coastal_cities: '/music/coastal-cities.mp3',
  open_grasslands: '/music/open-grasslands.mp3',
  desert_communities: '/music/desert-communities.mp3',
  forest_sanctuaries: '/music/forest-sanctuaries.mp3',
  ancient_libraries: '/music/ancient-libraries.mp3',
  
  // Context-specific
  dialogue: '/music/dialogue-theme.mp3',
  reflection: '/music/reflection-theme.mp3',
  synthesis: '/music/synthesis-theme.mp3',
  crisis: '/music/crisis-theme.mp3',
};

// Default fallback track
const DEFAULT_TRACK = '/music/menu-theme.mp3';

export function AudioManager() {
  const location = useLocation();
  const { currentRegionId } = useRegionStore();
  const { currentSession } = useGameStore();
  
  // Build music track mapping based on whether we have a session
  // For now, always use static tracks since generated music may not be ready
  // TODO: Add a check to see if generated music exists before using it
  const musicTracks = useMemo(() => {
    // Always use default static music paths for now
    // Session-specific music will be used once files are generated and verified
    return { ...DEFAULT_MUSIC_TRACKS };
  }, []);
  
  // Determine which track to play based on context
  const getCurrentTrack = (): string | null => {
    // Menu screen
    if (location.pathname === '/menu') {
      return musicTracks.menu;
    }
    
    // Game screen - check for region-specific music
    if (location.pathname.startsWith('/game/')) {
      if (currentRegionId && musicTracks[currentRegionId]) {
        return musicTracks[currentRegionId];
      }
      // Fallback to general game theme
      return musicTracks.dialogue || DEFAULT_TRACK;
    }
    
    // Journal/Reflection screens
    if (location.pathname.includes('/journal/') || location.pathname.includes('/insights/')) {
      return musicTracks.reflection || DEFAULT_TRACK;
    }
    
    // Default fallback
    return DEFAULT_TRACK;
  };

  const currentTrack = getCurrentTrack();

  if (!currentTrack) {
    return null;
  }

  // Check if track exists before trying to play (graceful degradation)
  // The MusicPlayer component will handle 404 errors gracefully
  // If session-specific music isn't ready yet, it will fall back to default static music
  if (process.env.NODE_ENV === 'development' && currentSession?.id) {
    // In development, log when using session-specific paths
    // Music may not be ready immediately after session creation
    if (currentTrack && currentTrack.startsWith('/api/v1/music/')) {
      // Track is session-specific - MusicPlayer will handle 404 if not ready
    }
  }

  // Don't render MusicPlayer if no track
  if (!currentTrack) {
    return null;
  }

  return (
    <MusicPlayer 
      track={currentTrack} 
      loop={true} 
      fadeIn={true}
      fadeOut={true}
    />
  );
}

