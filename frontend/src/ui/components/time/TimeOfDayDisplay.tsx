import React from 'react';
import type { TimePhase } from '@/types/timeOfDay';
import { Sun, SunMedium, Moon, MoonStar } from 'lucide-react';
import './TimeOfDayDisplay.css';

interface TimeOfDayDisplayProps {
  phase: TimePhase;
  dayNumber: number;
  phaseNumber: number;
  className?: string;
}

export function TimeOfDayDisplay({
  phase,
  dayNumber,
  phaseNumber,
  className = '',
}: TimeOfDayDisplayProps) {
  const getPhaseIcon = (phase: TimePhase) => {
    switch (phase) {
      case 'morning':
        return <Sun className="time-of-day-icon morning" />;
      case 'afternoon':
        return <SunMedium className="time-of-day-icon afternoon" />;
      case 'evening':
        return <Moon className="time-of-day-icon evening" />;
      case 'night':
        return <MoonStar className="time-of-day-icon night" />;
      default:
        return <Sun className="time-of-day-icon" />;
    }
  };

  const getPhaseLabel = (phase: TimePhase) => {
    return phase.charAt(0).toUpperCase() + phase.slice(1);
  };

  return (
    <div className={`time-of-day-display ${className}`}>
      <div className="time-of-day-content">
        {getPhaseIcon(phase)}
        <div className="time-of-day-info">
          <div className="time-of-day-phase">{getPhaseLabel(phase)}</div>
          <div className="time-of-day-day">Day {dayNumber}</div>
        </div>
      </div>
    </div>
  );
}

