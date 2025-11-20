# Quick Start: Get Music Files

## Easiest Method (5 minutes)

1. **Go to YouTube Audio Library**: https://studio.youtube.com/channel/UC/music
   - Or search "YouTube Audio Library" in Google
   - Click "Audio Library" in YouTube Studio

2. **Download these tracks** (filter by "No attribution required"):
   - Any calm/meditative track → rename to `menu-theme.mp3`
   - Any zen/meditation track → rename to `mountain-monasteries.mp3`
   - Any ambient track → rename to `dialogue-theme.mp3`
   - Any reflection/calm track → rename to `reflection-theme.mp3`

3. **Place all files in**: `frontend/public/music/`

4. **Copy the same file** for other tracks (temporary, until you get proper music):
   ```bash
   cd frontend/public/music
   cp menu-theme.mp3 coastal-cities.mp3
   cp menu-theme.mp3 open-grasslands.mp3
   cp menu-theme.mp3 desert-communities.mp3
   cp menu-theme.mp3 forest-sanctuaries.mp3
   cp menu-theme.mp3 ancient-libraries.mp3
   cp menu-theme.mp3 synthesis-theme.mp3
   cp menu-theme.mp3 crisis-theme.mp3
   ```

5. **Refresh your browser** and click anywhere on the page to start audio!

## Minimum Required Files

At minimum, you need:
- `menu-theme.mp3` (for menu screen)
- `dialogue-theme.mp3` (for game screen fallback)

The system will gracefully handle missing files, but you'll get 404 errors in console.

## Testing Without Music

If you just want to test the system works:
1. Create empty files named `menu-theme.mp3`, `dialogue-theme.mp3` (they'll error but won't crash)
2. Check browser console - you should see "Audio file failed to load" errors
3. This confirms the audio system is trying to play music

## Recommended Sources

- **YouTube Audio Library** - Free, no attribution, huge selection
- **Incompetech** - Free with attribution, high quality
- **Freesound.org** - Various licenses, search "meditation loop"

