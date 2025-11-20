import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import { AudioManager } from './AudioManager';
import { useRegionStore } from '@/store/regionStore';
import { MusicPlayer } from './MusicPlayer';

// Mock dependencies
vi.mock('@/store/regionStore', () => ({
  useRegionStore: vi.fn(),
}));

vi.mock('./MusicPlayer', () => ({
  MusicPlayer: vi.fn(() => <div data-testid="music-player">MusicPlayer</div>),
}));

// Mock useLocation
const mockLocation = { pathname: '/menu' };
vi.mock('react-router-dom', async () => {
  const actual = await vi.importActual('react-router-dom');
  return {
    ...actual,
    useLocation: () => mockLocation,
  };
});

describe('AudioManager', () => {
  let mockRegionStore: ReturnType<typeof useRegionStore>;

  beforeEach(() => {
    mockRegionStore = {
      currentRegionId: null,
      regions: [],
      isLoading: false,
      error: null,
      manager: null,
      setManager: vi.fn(),
      loadRegions: vi.fn(),
      setCurrentRegion: vi.fn(),
      travelToRegion: vi.fn(),
      loadRegionState: vi.fn(),
      clearRegions: vi.fn(),
    };
    
    (useRegionStore as any).mockReturnValue(mockRegionStore);
    vi.clearAllMocks();
  });

  const renderWithRouter = (pathname: string) => {
    mockLocation.pathname = pathname;
    return render(
      <BrowserRouter>
        <AudioManager />
      </BrowserRouter>
    );
  };

  describe('menu screen', () => {
    it('should play menu theme on /menu route', () => {
      renderWithRouter('/menu');
      
      expect(MusicPlayer).toHaveBeenCalledWith(
        expect.objectContaining({
          track: '/music/menu-theme.mp3',
          loop: true,
          fadeIn: true,
          fadeOut: true,
        }),
        {}
      );
    });
  });

  describe('game screen', () => {
    it('should play region-specific music when in game with region', () => {
      mockRegionStore.currentRegionId = 'mountain_monasteries';
      renderWithRouter('/game/123');
      
      expect(MusicPlayer).toHaveBeenCalledWith(
        expect.objectContaining({
          track: '/music/mountain-monasteries.mp3',
        }),
        {}
      );
    });

    it('should play dialogue theme when in game without region', () => {
      mockRegionStore.currentRegionId = null;
      renderWithRouter('/game/123');
      
      expect(MusicPlayer).toHaveBeenCalledWith(
        expect.objectContaining({
          track: '/music/dialogue-theme.mp3',
        }),
        {}
      );
    });

    it('should play coastal cities theme for coastal_cities region', () => {
      mockRegionStore.currentRegionId = 'coastal_cities';
      renderWithRouter('/game/123');
      
      expect(MusicPlayer).toHaveBeenCalledWith(
        expect.objectContaining({
          track: '/music/coastal-cities.mp3',
        }),
        {}
      );
    });

    it('should play open grasslands theme for open_grasslands region', () => {
      mockRegionStore.currentRegionId = 'open_grasslands';
      renderWithRouter('/game/123');
      
      expect(MusicPlayer).toHaveBeenCalledWith(
        expect.objectContaining({
          track: '/music/open-grasslands.mp3',
        }),
        {}
      );
    });

    it('should play desert communities theme for desert_communities region', () => {
      mockRegionStore.currentRegionId = 'desert_communities';
      renderWithRouter('/game/123');
      
      expect(MusicPlayer).toHaveBeenCalledWith(
        expect.objectContaining({
          track: '/music/desert-communities.mp3',
        }),
        {}
      );
    });

    it('should play forest sanctuaries theme for forest_sanctuaries region', () => {
      mockRegionStore.currentRegionId = 'forest_sanctuaries';
      renderWithRouter('/game/123');
      
      expect(MusicPlayer).toHaveBeenCalledWith(
        expect.objectContaining({
          track: '/music/forest-sanctuaries.mp3',
        }),
        {}
      );
    });

    it('should play ancient libraries theme for ancient_libraries region', () => {
      mockRegionStore.currentRegionId = 'ancient_libraries';
      renderWithRouter('/game/123');
      
      expect(MusicPlayer).toHaveBeenCalledWith(
        expect.objectContaining({
          track: '/music/ancient-libraries.mp3',
        }),
        {}
      );
    });
  });

  describe('journal and reflection screens', () => {
    it('should play reflection theme on journal screen', () => {
      renderWithRouter('/journal/123');
      
      expect(MusicPlayer).toHaveBeenCalledWith(
        expect.objectContaining({
          track: '/music/reflection-theme.mp3',
        }),
        {}
      );
    });

    it('should play reflection theme on insights screen', () => {
      renderWithRouter('/insights/123');
      
      expect(MusicPlayer).toHaveBeenCalledWith(
        expect.objectContaining({
          track: '/music/reflection-theme.mp3',
        }),
        {}
      );
    });
  });

  describe('default fallback', () => {
    it('should play menu theme as default for unknown routes', () => {
      renderWithRouter('/unknown/route');
      
      expect(MusicPlayer).toHaveBeenCalledWith(
        expect.objectContaining({
          track: '/music/menu-theme.mp3',
        }),
        {}
      );
    });
  });

  describe('music player props', () => {
    it('should always pass loop, fadeIn, and fadeOut as true', () => {
      renderWithRouter('/menu');
      
      expect(MusicPlayer).toHaveBeenCalledWith(
        expect.objectContaining({
          loop: true,
          fadeIn: true,
          fadeOut: true,
        }),
        {}
      );
    });
  });

  describe('region changes', () => {
    it('should update music when region changes', () => {
      mockRegionStore.currentRegionId = 'mountain_monasteries';
      const { rerender } = renderWithRouter('/game/123');
      
      expect(MusicPlayer).toHaveBeenCalledWith(
        expect.objectContaining({
          track: '/music/mountain-monasteries.mp3',
        }),
        {}
      );
      
      // Change region
      mockRegionStore.currentRegionId = 'coastal_cities';
      (useRegionStore as any).mockReturnValue(mockRegionStore);
      rerender(
        <BrowserRouter>
          <AudioManager />
        </BrowserRouter>
      );
      
      expect(MusicPlayer).toHaveBeenCalledWith(
        expect.objectContaining({
          track: '/music/coastal-cities.mp3',
        }),
        {}
      );
    });
  });
});

