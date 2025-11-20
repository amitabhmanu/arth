import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';
import { render, waitFor, act } from '@testing-library/react';
import { MusicPlayer } from './MusicPlayer';
import { useAudioStore } from '@/store/audioStore';

// Mock HTMLAudioElement
class MockAudio {
  src = '';
  volume = 1;
  loop = false;
  paused = true;
  preload = 'auto';
  play = vi.fn().mockResolvedValue(undefined);
  pause = vi.fn().mockImplementation(() => {
    this.paused = true;
  });
  load = vi.fn();
  addEventListener = vi.fn();
  removeEventListener = vi.fn();
}

// Mock useAudioStore
vi.mock('@/store/audioStore', () => ({
  useAudioStore: vi.fn(),
}));

describe('MusicPlayer', () => {
  let mockAudio: MockAudio;
  let mockStore: ReturnType<typeof useAudioStore>;

  beforeEach(() => {
    mockAudio = new MockAudio();
    
    // Mock document.createElement to return our mock audio
    const originalCreateElement = document.createElement.bind(document);
    vi.spyOn(document, 'createElement').mockImplementation((tagName) => {
      if (tagName === 'audio') {
        return mockAudio as any;
      }
      return originalCreateElement(tagName);
    });
    
    // Reset store mock
    mockStore = {
      enabled: true,
      volume: 0.5,
      currentTrack: null,
      isPlaying: false,
      fadeDuration: 2000,
      setEnabled: vi.fn(),
      setVolume: vi.fn(),
      setCurrentTrack: vi.fn(),
      setIsPlaying: vi.fn(),
      setFadeDuration: vi.fn(),
    };
    
    (useAudioStore as any).mockReturnValue(mockStore);
    
    // Clear all mocks
    vi.clearAllMocks();
    vi.useFakeTimers();
  });

  afterEach(() => {
    vi.useRealTimers();
    vi.restoreAllMocks();
  });

  it('should render audio element', () => {
    const { container } = render(<MusicPlayer track="/music/test.mp3" />);
    
    const audioElement = container.querySelector('audio');
    expect(audioElement).toBeInTheDocument();
    expect(audioElement?.getAttribute('preload')).toBe('auto');
  });

  it('should set audio src and loop when track is provided', async () => {
    render(<MusicPlayer track="/music/test.mp3" loop={true} />);
    
    await act(async () => {
      await waitFor(() => {
        expect(mockAudio.src).toBe('/music/test.mp3');
        expect(mockAudio.loop).toBe(true);
      });
    });
  });

  it('should start playing when enabled and track is set', async () => {
    mockStore.enabled = true;
    mockStore.currentTrack = null;
    
    render(<MusicPlayer track="/music/test.mp3" />);
    
    await act(async () => {
      await waitFor(() => {
        expect(mockAudio.play).toHaveBeenCalled();
      });
    });
  });

  it('should not play when disabled', async () => {
    mockStore.enabled = false;
    
    render(<MusicPlayer track="/music/test.mp3" />);
    
    await act(async () => {
      await waitFor(() => {
        expect(mockAudio.play).not.toHaveBeenCalled();
      }, { timeout: 100 });
    });
  });

  it('should fade in when fadeIn is true', async () => {
    mockStore.enabled = true;
    mockStore.currentTrack = null;
    mockStore.volume = 0.5;
    
    render(<MusicPlayer track="/music/test.mp3" fadeIn={true} />);
    
    await act(async () => {
      await waitFor(() => {
        expect(mockAudio.play).toHaveBeenCalled();
      });
      
      // Fast-forward time to simulate fade
      vi.advanceTimersByTime(100);
    });
    
    // Volume should start at 0 and gradually increase
    expect(mockAudio.volume).toBeLessThanOrEqual(0.5);
  });

  it('should set volume immediately when fadeIn is false', async () => {
    mockStore.enabled = true;
    mockStore.currentTrack = null;
    mockStore.volume = 0.7;
    
    render(<MusicPlayer track="/music/test.mp3" fadeIn={false} />);
    
    await act(async () => {
      await waitFor(() => {
        expect(mockAudio.volume).toBe(0.7);
      });
    });
  });

  it('should update volume when store volume changes', async () => {
    mockStore.enabled = true;
    mockStore.currentTrack = '/music/test.mp3';
    mockStore.volume = 0.5;
    
    const { rerender } = render(<MusicPlayer track="/music/test.mp3" />);
    
    await act(async () => {
      await waitFor(() => {
        expect(mockAudio.volume).toBe(0.5);
      });
    });
    
    // Update volume in store
    mockStore.volume = 0.8;
    (useAudioStore as any).mockReturnValue(mockStore);
    rerender(<MusicPlayer track="/music/test.mp3" />);
    
    await act(async () => {
      await waitFor(() => {
        expect(mockAudio.volume).toBe(0.8);
      });
    });
  });

  it('should pause when disabled', async () => {
    mockStore.enabled = true;
    mockStore.currentTrack = '/music/test.mp3';
    mockStore.isPlaying = true;
    
    const { rerender } = render(<MusicPlayer track="/music/test.mp3" />);
    
    await act(async () => {
      await waitFor(() => {
        expect(mockAudio.play).toHaveBeenCalled();
      });
    });
    
    // Disable audio
    mockStore.enabled = false;
    (useAudioStore as any).mockReturnValue(mockStore);
    rerender(<MusicPlayer track="/music/test.mp3" />);
    
    await act(async () => {
      await waitFor(() => {
        expect(mockAudio.pause).toHaveBeenCalled();
      });
    });
  });

  it('should handle track switching with fade out', async () => {
    mockStore.enabled = true;
    mockStore.currentTrack = '/music/old-track.mp3';
    mockStore.isPlaying = true;
    
    const { rerender } = render(<MusicPlayer track="/music/old-track.mp3" />);
    
    await act(async () => {
      await waitFor(() => {
        expect(mockAudio.play).toHaveBeenCalled();
      });
    });
    
    // Switch to new track
    rerender(<MusicPlayer track="/music/new-track.mp3" />);
    
    // Should fade out old track first
    await act(async () => {
      vi.advanceTimersByTime(2100); // Advance past fade duration
      await waitFor(() => {
        expect(mockAudio.pause).toHaveBeenCalled();
      });
    });
  });

  it('should handle autoplay restrictions gracefully', async () => {
    mockStore.enabled = true;
    mockStore.currentTrack = null;
    
    // Mock play to reject (autoplay blocked)
    mockAudio.play = vi.fn().mockRejectedValue(new Error('Autoplay blocked'));
    
    const consoleSpy = vi.spyOn(console, 'warn').mockImplementation(() => {});
    
    render(<MusicPlayer track="/music/test.mp3" />);
    
    await act(async () => {
      await waitFor(() => {
        expect(mockAudio.play).toHaveBeenCalled();
        // Should not throw error, just log warning
      });
    });
    
    expect(consoleSpy).toHaveBeenCalled();
    consoleSpy.mockRestore();
  });

  it('should cleanup intervals on unmount', async () => {
    mockStore.enabled = true;
    mockStore.currentTrack = null;
    
    const { unmount } = render(<MusicPlayer track="/music/test.mp3" fadeIn={true} />);
    
    await act(async () => {
      await waitFor(() => {
        expect(mockAudio.play).toHaveBeenCalled();
      });
      
      // Advance timers to start fade
      vi.advanceTimersByTime(100);
    });
    
    unmount();
    
    // Fast-forward to ensure no errors from cleared intervals
    act(() => {
      vi.advanceTimersByTime(3000);
    });
    
    // Should not throw errors
    expect(true).toBe(true);
  });
});

