import React, { useEffect, useRef } from 'react';
import { useAudioStore } from '@/store/audioStore';

interface MusicPlayerProps {
  track: string;
  loop?: boolean;
  fadeIn?: boolean;
  fadeOut?: boolean;
}

export function MusicPlayer({ 
  track, 
  loop = true, 
  fadeIn = true,
  fadeOut = true,
}: MusicPlayerProps) {
  const audioRef = useRef<HTMLAudioElement>(null);
  const fadeIntervalRef = useRef<NodeJS.Timeout | null>(null);
  const { 
    enabled, 
    volume, 
    currentTrack, 
    isPlaying, 
    setCurrentTrack, 
    setIsPlaying,
    fadeDuration 
  } = useAudioStore();

  // Cleanup function
  const cleanup = () => {
    if (fadeIntervalRef.current) {
      clearInterval(fadeIntervalRef.current);
      fadeIntervalRef.current = null;
    }
  };

  // Fade in effect
  const fadeInAudio = (audio: HTMLAudioElement, targetVolume: number) => {
    if (!fadeIn) {
      audio.volume = targetVolume;
      return;
    }

    audio.volume = 0;
    const steps = 20;
    const stepDuration = fadeDuration / steps;
    const volumeStep = targetVolume / steps;
    let currentStep = 0;

    fadeIntervalRef.current = setInterval(() => {
      currentStep++;
      if (currentStep >= steps) {
        audio.volume = targetVolume;
        cleanup();
      } else {
        audio.volume = Math.min(volumeStep * currentStep, targetVolume);
      }
    }, stepDuration);
  };

  // Fade out effect
  const fadeOutAudio = (audio: HTMLAudioElement, callback: () => void) => {
    if (!fadeOut) {
      audio.pause();
      callback();
      return;
    }

    const steps = 20;
    const stepDuration = fadeDuration / steps;
    const volumeStep = audio.volume / steps;
    let currentStep = 0;

    fadeIntervalRef.current = setInterval(() => {
      currentStep++;
      if (currentStep >= steps) {
        audio.pause();
        audio.volume = 0;
        cleanup();
        callback();
      } else {
        audio.volume = Math.max(audio.volume - volumeStep, 0);
      }
    }, stepDuration);
  };

  useEffect(() => {
    if (!audioRef.current) return;

    const audio = audioRef.current;

    // If disabled or no track, stop playing
    if (!enabled || !track) {
      if (currentTrack === track && isPlaying) {
        fadeOutAudio(audio, () => {
          setIsPlaying(false);
          setCurrentTrack(null);
        });
      }
      return;
    }

    // If this is a new track, start playing it
    // Also check if the audio element's src doesn't match the track
    const currentSrc = audio.src ? new URL(audio.src).pathname : '';
    const trackPath = track.startsWith('http') ? new URL(track).pathname : track;
    const srcMatches = currentSrc && (currentSrc.includes(trackPath.split('/').pop() || '') || currentSrc === trackPath);
    
    if (track !== currentTrack || !srcMatches) {
      // Stop any current playback first
      if (audioRef.current) {
        try {
          audioRef.current.pause();
          audioRef.current.src = '';
          cleanup();
        } catch (e) {
          // Ignore errors when cleaning up
        }
      }

      // Fade out current track if playing
      if (currentTrack && isPlaying && audioRef.current) {
        fadeOutAudio(audio, () => {
          // Start new track - use current audioRef to ensure we have the right element
          const currentAudio = audioRef.current;
          if (!currentAudio) return;
          
          // Remove old error handlers
          currentAudio.onerror = null;
          
          currentAudio.src = track;
          currentAudio.loop = loop;
          currentAudio.volume = 0;
          
          // Handle audio load errors - only log once, don't set state to avoid loops
          const errorHandler = (e: Event) => {
            const audioEl = e.target as HTMLAudioElement;
            if (audioEl.error) {
              // Only log in development, and only for session-specific tracks (API paths)
              // Static files should exist, so we log those as warnings
              if (audioEl.error.code === 4) {
                // MEDIA_ERR_SRC_NOT_SUPPORTED or 404
                if (track.startsWith('/api/v1/music/')) {
                  // Session-specific generated music - this is expected if not ready yet
                  // Only log at debug level to reduce noise
                  if (process.env.NODE_ENV === 'development') {
                    console.debug(`Generated music file not ready yet: ${track.split('/').pop()}. Will be available once generation completes.`);
                  }
                } else {
                  // Static file - this might be a real issue
                  if (process.env.NODE_ENV === 'development') {
                    console.warn(`Static audio file not found: ${track}`);
                  }
                }
              } else if (audioEl.error.code !== 0) {
                // Other errors (not MEDIA_ERR_ABORTED)
                if (process.env.NODE_ENV === 'development') {
                  console.warn(`Audio load error (code ${audioEl.error.code}): ${track}`);
                }
              }
            }
            // Don't update state here to avoid re-renders
            // Reset audio src to prevent retry loops
            if (audioEl.src) {
              audioEl.src = '';
            }
          };
          currentAudio.addEventListener('error', errorHandler, { once: true });

          // Wait for audio to be ready before playing
          currentAudio.addEventListener('canplay', () => {
            const playPromise = currentAudio.play();
            if (playPromise !== undefined) {
              playPromise
                .then(() => {
                  setCurrentTrack(track);
                  setIsPlaying(true);
                  fadeInAudio(currentAudio, volume);
                })
                .catch((error) => {
                  // Only log autoplay errors, not other errors
                  if (error.name === 'NotAllowedError') {
                    console.info('User interaction required to start playback. Click anywhere to enable audio.');
                  }
                  setCurrentTrack(track);
                });
            }
          }, { once: true });

          // Try to load the audio
          currentAudio.load();
        });
      } else {
        // No current track, just start
        // Remove old error handlers
        audio.onerror = null;
        
        audio.src = track;
        audio.loop = loop;
        audio.volume = 0;
        
        // Handle audio load errors - only log once, don't set state to avoid loops
        const errorHandler = (e: Event) => {
          const audioEl = e.target as HTMLAudioElement;
          if (audioEl.error) {
            // Only log in development, and only for session-specific tracks (API paths)
            // Static files should exist, so we log those as warnings
            if (audioEl.error.code === 4) {
              // MEDIA_ERR_SRC_NOT_SUPPORTED or 404
              if (track.startsWith('/api/v1/music/')) {
                // Session-specific generated music - this is expected if not ready yet
                // Only log at debug level to reduce noise
                if (process.env.NODE_ENV === 'development') {
                  console.debug(`Generated music file not ready yet: ${track.split('/').pop()}. Will be available once generation completes.`);
                }
              } else {
                // Static file - this might be a real issue
                if (process.env.NODE_ENV === 'development') {
                  console.warn(`Static audio file not found: ${track}`);
                }
              }
            } else if (audioEl.error.code !== 0) {
              // Other errors (not MEDIA_ERR_ABORTED)
              if (process.env.NODE_ENV === 'development') {
                console.warn(`Audio load error (code ${audioEl.error.code}): ${track}`);
              }
            }
          }
          // Don't update state here to avoid re-renders
          // Reset audio src to prevent retry loops
          if (audioEl.src) {
            audioEl.src = '';
          }
        };
        audio.addEventListener('error', errorHandler, { once: true });

        // Wait for audio to be ready before playing
        audio.addEventListener('canplay', () => {
          const playPromise = audio.play();
          if (playPromise !== undefined) {
            playPromise
              .then(() => {
                setCurrentTrack(track);
                setIsPlaying(true);
                fadeInAudio(audio, volume);
              })
              .catch((error) => {
                // Only log autoplay errors, not other errors
                if (error.name === 'NotAllowedError') {
                  console.info('User interaction required to start playback. Click anywhere to enable audio.');
                }
                setCurrentTrack(track);
                setIsPlaying(false);
              });
          } else {
            // If play() returns undefined, assume it worked
            setCurrentTrack(track);
            setIsPlaying(true);
            fadeInAudio(audio, volume);
          }
        }, { once: true });

        // Try to load the audio
        audio.load();
      }
    }

    return () => {
      cleanup();
    };
  }, [enabled, track, currentTrack, loop, fadeIn, fadeOut, volume, isPlaying, setCurrentTrack, setIsPlaying, fadeDuration]);

  // Update volume when it changes
  useEffect(() => {
    if (audioRef.current && currentTrack === track && enabled) {
      audioRef.current.volume = volume;
    }
  }, [volume, enabled, currentTrack, track]);

  // Handle play/pause based on enabled state
  useEffect(() => {
    if (!audioRef.current || currentTrack !== track) return;

    const audio = audioRef.current;
    
    // Only manage play/pause if the track matches
    if (currentTrack === track) {
      if (enabled && isPlaying) {
        // Only try to play if audio is ready and not already playing
        if (audio.readyState >= 2 && audio.paused) { // HAVE_CURRENT_DATA or higher
          audio.play().catch((error) => {
            // Suppress expected errors: autoplay blocked, aborted by pause, or interrupted by new load
            if (error.name !== 'NotAllowedError' && 
                error.name !== 'AbortError' && 
                !error.message?.includes('interrupted')) {
              if (process.env.NODE_ENV === 'development') {
                console.warn('Audio play error:', error);
              }
            }
          });
        }
      } else if (!enabled || !isPlaying) {
        // Only pause if actually playing
        if (!audio.paused) {
          audio.pause();
        }
      }
    }
  }, [enabled, isPlaying, currentTrack, track]);

  // Add click handler to start audio after user interaction (for autoplay restrictions)
  useEffect(() => {
    if (!enabled || !track || isPlaying) return;

    const handleUserInteraction = (event: Event) => {
      try {
        const audio = audioRef.current;
        if (!audio) {
          if (process.env.NODE_ENV === 'development') {
            console.warn('Audio element not found when user interacted');
          }
          return;
        }
        
        if (process.env.NODE_ENV === 'development') {
          console.log('User interaction detected, attempting to play audio:', track);
        }
        
        // Always set the track source
        try {
          // Load the audio first
          audio.src = track;
          audio.loop = loop;
          audio.volume = 0;
          
          // Wait for audio to be ready, then play
          const playWhenReady = () => {
            const playPromise = audio.play();
            if (playPromise !== undefined) {
              playPromise
                .then(() => {
                  if (process.env.NODE_ENV === 'development') {
                    console.log('Audio playback started successfully');
                  }
                  setIsPlaying(true);
                  setCurrentTrack(track);
                  if (audioRef.current) {
                    fadeInAudio(audioRef.current, volume);
                  }
                })
                .catch((error) => {
                  if (process.env.NODE_ENV === 'development') {
                    console.error('Failed to start audio after user interaction:', error);
                  }
                });
            } else {
              // If play() returns undefined, assume it worked
              setIsPlaying(true);
              setCurrentTrack(track);
              if (audioRef.current) {
                fadeInAudio(audioRef.current, volume);
              }
            }
          };
          
          // If audio is already loaded, play immediately
          if (audio.readyState >= 2) {
            playWhenReady();
          } else {
            // Otherwise wait for it to load
            audio.addEventListener('canplay', playWhenReady, { once: true });
            audio.load();
          }
        } catch (error) {
          if (process.env.NODE_ENV === 'development') {
            console.error('Failed to set audio properties:', error);
          }
          return;
        }
      } catch (error) {
        if (process.env.NODE_ENV === 'development') {
          console.error('Error in user interaction handler:', error);
        }
      }
    };

    // Only log in development to reduce console noise
    if (process.env.NODE_ENV === 'development') {
      console.log('Setting up user interaction listeners for audio playback');
    }
    // Try to start on any user interaction
    // Use capture phase and multiple event types for better coverage
    const events = ['click', 'keydown', 'touchstart', 'mousedown'];
    events.forEach(eventType => {
      document.addEventListener(eventType, handleUserInteraction, { once: true, capture: true });
    });

    return () => {
      events.forEach(eventType => {
        document.removeEventListener(eventType, handleUserInteraction, { capture: true });
      });
    };
  }, [enabled, track, isPlaying, loop, volume, currentTrack, setCurrentTrack, setIsPlaying, fadeIn, fadeDuration]);

  // Debug: Log audio state in development
  useEffect(() => {
    if (process.env.NODE_ENV === 'development' && audioRef.current) {
      const audio = audioRef.current;
      const logState = () => {
        console.log('Audio state:', {
          src: audio.src,
          paused: audio.paused,
          readyState: audio.readyState,
          currentTrack,
          isPlaying,
          enabled,
          track
        });
      };
      
      // Log initial state
      logState();
      
      // Log on state changes
      audio.addEventListener('loadstart', logState);
      audio.addEventListener('canplay', logState);
      audio.addEventListener('play', () => {
        console.log('Audio started playing!');
        logState();
      });
      audio.addEventListener('pause', logState);
      audio.addEventListener('error', () => {
        if (audio.error) {
          // Only log if it's a real error (not just loading issues)
          if (audio.error.code !== 4 || !track.startsWith('/api/v1/music/')) {
            console.error('Audio error:', {
              code: audio.error.code,
              message: audio.error.message,
              src: audio.src,
              track
            });
          }
        }
        logState();
      }, { once: true });
      
      return () => {
        audio.removeEventListener('loadstart', logState);
        audio.removeEventListener('canplay', logState);
        audio.removeEventListener('play', logState);
        audio.removeEventListener('pause', logState);
      };
    }
  }, [currentTrack, isPlaying, enabled, track]);

  return <audio ref={audioRef} preload="auto" />;
}

