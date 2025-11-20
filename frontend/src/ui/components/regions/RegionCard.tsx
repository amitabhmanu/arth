import React from 'react';
import type { Region } from '@/types/regions';
import { 
  BookOpen,      // For investigations
  UserCircle,    // For mentor
  MapPin,        // For locations
  Eye,           // For discoveries/observations
  Lock,          // For locked features
  Sparkles       // For available features
} from 'lucide-react';
import './RegionCard.css';

export interface RegionFeature {
  type: 'mentor' | 'investigations' | 'locations' | 'discoveries';
  available: boolean;
  count?: number;
  unlockRequirement?: {
    type: 'relationship_level' | 'visit_count' | 'prerequisite';
    value: string | number;
    current?: number;
  };
}

interface RegionCardProps {
  region: Region;
  isCurrent?: boolean;
  hasChanges?: boolean;
  travelCost?: number;
  onClick?: () => void;
  // New props for features
  features?: RegionFeature[];
  relationshipLevel?: number; // Current relationship level with region's mentor
  visitCount?: number; // Total visits to this region
}

export const RegionCard: React.FC<RegionCardProps> = ({
  region,
  isCurrent = false,
  hasChanges = false,
  travelCost = 1,
  onClick,
  features = [],
  relationshipLevel = 0,
  visitCount = 0,
}) => {
  const getFeatureIcon = (type: string) => {
    switch (type) {
      case 'mentor':
        return <UserCircle className="region-card__feature-icon-svg" />;
      case 'investigations':
        return <BookOpen className="region-card__feature-icon-svg" />;
      case 'locations':
        return <MapPin className="region-card__feature-icon-svg" />;
      case 'discoveries':
        return <Eye className="region-card__feature-icon-svg" />;
      default:
        return null;
    }
  };

  const formatUnlockRequirement = (req?: RegionFeature['unlockRequirement']) => {
    if (!req) return null;
    
    switch (req.type) {
      case 'relationship_level':
        const minLevel = typeof req.value === 'string' 
          ? parseInt(req.value.replace('>=', '').trim()) 
          : req.value;
        const current = req.current !== undefined ? req.current : relationshipLevel;
        const met = current >= minLevel;
        return (
          <span className={`region-card__unlock-req ${met ? 'region-card__unlock-req--met' : ''}`}>
            {met ? <Sparkles className="region-card__unlock-icon" size={12} /> : <Lock className="region-card__unlock-icon" size={12} />}
            Relationship {minLevel} ({current}/{minLevel})
          </span>
        );
      case 'visit_count':
        const minVisits = typeof req.value === 'number' ? req.value : parseInt(String(req.value));
        const visits = req.current !== undefined ? req.current : visitCount;
        const visitsMet = visits >= minVisits;
        return (
          <span className={`region-card__unlock-req ${visitsMet ? 'region-card__unlock-req--met' : ''}`}>
            {visitsMet ? <Sparkles className="region-card__unlock-icon" size={12} /> : <Lock className="region-card__unlock-icon" size={12} />}
            {minVisits} visit{minVisits !== 1 ? 's' : ''} ({visits}/{minVisits})
          </span>
        );
      case 'prerequisite':
        return (
          <span className="region-card__unlock-req">
            <Lock className="region-card__unlock-icon" size={12} />
            Complete: {req.value}
          </span>
        );
      default:
        return null;
    }
  };

  const handleClick = () => {
    onClick?.();
  };

  return (
    <div
      className={`region-card ${isCurrent ? 'region-card--current' : ''} ${hasChanges ? 'region-card--has-changes' : ''}`}
      onClick={handleClick}
      role="button"
      tabIndex={0}
      onKeyDown={(e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          onClick?.();
        }
      }}
      aria-label={`${region.name} region${isCurrent ? ' (current)' : ''}`}
    >
      <div className="region-card__header">
        <h3 className="region-card__name">{region.name}</h3>
        {isCurrent && (
          <span className="region-card__badge" aria-label="Current region">
            Current
          </span>
        )}
        {hasChanges && (
          <span className="region-card__change-indicator" aria-label="Has changes">
            ✨
          </span>
        )}
      </div>
      <p className="region-card__description">{region.description}</p>
      
      {/* Feature Icons with Unlock Requirements */}
      {features.length > 0 && (
        <div className="region-card__features">
          {features.map((feature, index) => (
            <div key={index} className={`region-card__feature ${feature.available ? 'region-card__feature--available' : 'region-card__feature--locked'}`}>
              <div className="region-card__feature-header">
                {getFeatureIcon(feature.type)}
                <span className="region-card__feature-label">
                  {feature.type === 'mentor' && 'Mentor'}
                  {feature.type === 'investigations' && `Investigation${feature.count !== 1 ? 's' : ''}`}
                  {feature.type === 'locations' && `Location${feature.count !== 1 ? 's' : ''}`}
                  {feature.type === 'discoveries' && 'Discoveries'}
                  {feature.count !== undefined && ` (${feature.count})`}
                </span>
                {feature.available ? (
                  <Sparkles className="region-card__feature-status" size={14} />
                ) : (
                  <Lock className="region-card__feature-status" size={14} />
                )}
              </div>
              {!feature.available && feature.unlockRequirement && (
                <div className="region-card__feature-requirement">
                  {formatUnlockRequirement(feature.unlockRequirement)}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
      
      <div className="region-card__footer">
        <span className="region-card__philosophy">{region.philosophy}</span>
        {!isCurrent && (
          <span className="region-card__travel-cost">
            Travel: {travelCost} point{travelCost !== 1 ? 's' : ''}
          </span>
        )}
      </div>
    </div>
  );
};

