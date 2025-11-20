import { describe, it, expect } from 'vitest';
import { tips, getTipsForScreen, getTipById } from './tips';

describe('tips configuration', () => {
  describe('tips array', () => {
    it('should have tips defined', () => {
      expect(tips.length).toBeGreaterThan(0);
    });

    it('should have all required fields for each tip', () => {
      tips.forEach((tip) => {
        expect(tip.id).toBeTruthy();
        expect(tip.title).toBeTruthy();
        expect(tip.content).toBeTruthy();
        expect(tip.screen).toBeTruthy();
      });
    });

    it('should have unique tip IDs', () => {
      const ids = tips.map((tip) => tip.id);
      const uniqueIds = new Set(ids);
      expect(uniqueIds.size).toBe(ids.length);
    });

    it('should have valid position values', () => {
      tips.forEach((tip) => {
        if (tip.position) {
          expect(['top-right', 'bottom-right']).toContain(tip.position);
        }
      });
    });
  });

  describe('getTipsForScreen', () => {
    it('should return tips for a specific screen', () => {
      const worldStateTips = getTipsForScreen('world-state');
      expect(worldStateTips.length).toBeGreaterThan(0);
      worldStateTips.forEach((tip) => {
        expect(tip.screen).toBe('world-state');
      });
    });

    it('should return empty array for non-existent screen', () => {
      const tips = getTipsForScreen('non-existent-screen');
      expect(tips).toEqual([]);
    });

    it('should return all tips for world-state screen', () => {
      const worldStateTips = getTipsForScreen('world-state');
      expect(worldStateTips.length).toBe(3);
      expect(worldStateTips.map((t) => t.id)).toContain('world-state-intro');
      expect(worldStateTips.map((t) => t.id)).toContain('world-state-empty');
      expect(worldStateTips.map((t) => t.id)).toContain('world-state-queue');
    });

    it('should return tips for dialogue screen', () => {
      const dialogueTips = getTipsForScreen('dialogue');
      expect(dialogueTips.length).toBe(2);
      expect(dialogueTips.map((t) => t.id)).toContain('dialogue-intro');
      expect(dialogueTips.map((t) => t.id)).toContain('dialogue-choices');
    });
  });

  describe('getTipById', () => {
    it('should return tip for valid ID', () => {
      const tip = getTipById('world-state-intro');
      expect(tip).toBeDefined();
      expect(tip?.id).toBe('world-state-intro');
      expect(tip?.title).toBe('Reflection');
    });

    it('should return undefined for invalid ID', () => {
      const tip = getTipById('non-existent-tip');
      expect(tip).toBeUndefined();
    });

    it('should return correct tip data', () => {
      const tip = getTipById('dialogue-intro');
      expect(tip).toBeDefined();
      expect(tip?.screen).toBe('dialogue');
      expect(tip?.icon).toBe('💭');
      expect(tip?.position).toBe('top-right');
    });
  });

  describe('tip content quality', () => {
    it('should have meaningful titles', () => {
      tips.forEach((tip) => {
        expect(tip.title.length).toBeGreaterThan(0);
        expect(tip.title.length).toBeLessThan(50); // Reasonable length
      });
    });

    it('should have meaningful content', () => {
      tips.forEach((tip) => {
        expect(tip.content.length).toBeGreaterThan(20); // Minimum content length
      });
    });

    it('should have icons for all tips', () => {
      tips.forEach((tip) => {
        expect(tip.icon).toBeDefined();
        expect(tip.icon?.length).toBeGreaterThan(0);
      });
    });
  });
});

