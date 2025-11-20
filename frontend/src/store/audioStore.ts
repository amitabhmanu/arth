import { create } from 'zustand';
import { persist } from 'zustand/middleware';

interface AudioState {
  enabled: boolean;
  volume: number;
  currentTrack: string | null;
  isPlaying: boolean;
  fadeDuration: number;
  setEnabled: (enabled: boolean) => void;
  setVolume: (volume: number) => void;
  setCurrentTrack: (track: string | null) => void;
  setIsPlaying: (isPlaying: boolean) => void;
  setFadeDuration: (duration: number) => void;
}

export const useAudioStore = create<AudioState>()(
  persist(
    (set) => ({
      enabled: true,
      volume: 0.5,
      currentTrack: null,
      isPlaying: false,
      fadeDuration: 2000, // 2 seconds fade
      setEnabled: (enabled) => set({ enabled }),
      setVolume: (volume) => set({ volume: Math.max(0, Math.min(1, volume)) }),
      setCurrentTrack: (currentTrack) => set({ currentTrack }),
      setIsPlaying: (isPlaying) => set({ isPlaying }),
      setFadeDuration: (duration) => set({ fadeDuration: duration }),
    }),
    {
      name: 'arth-audio-settings',
    }
  )
);

