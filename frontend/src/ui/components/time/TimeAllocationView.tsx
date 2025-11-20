import React from 'react';
import { useTimeStore } from '@/store/timeStore';
import type { Activity } from '@/types/time';
import './TimeAllocationView.css';

export const TimeAllocationView: React.FC = () => {
  const { manager } = useTimeStore();

  if (!manager) {
    return <div>Loading time allocation...</div>;
  }

  const allocation = manager.getAllocation();
  const activities = allocation.activities || [];

  return (
    <div className="time-allocation-view">
      <div className="time-allocation-view__status">
        <div className="time-allocation-view__stat">
          <span className="time-allocation-view__stat-label">Date:</span>
          <span className="time-allocation-view__stat-value">
            {new Date(allocation.currentDate).toLocaleDateString()}
          </span>
        </div>
        <div className="time-allocation-view__stat">
          <span className="time-allocation-view__stat-label">Used:</span>
          <span className="time-allocation-view__stat-value">
            {allocation.usedAttentionPoints} / {allocation.totalAttentionPoints}
          </span>
        </div>
        <div className="time-allocation-view__stat">
          <span className="time-allocation-view__stat-label">Remaining:</span>
          <span className="time-allocation-view__stat-value">
            {manager.getRemainingPoints()}
          </span>
        </div>
      </div>

      {activities.length > 0 && (
        <div className="time-allocation-view__activities">
          <h3 className="time-allocation-view__activities-title">Today's Activities</h3>
          <ul className="time-allocation-view__activities-list">
            {activities.map((activity: Activity) => (
              <li key={activity.id} className="time-allocation-view__activity">
                <span className="time-allocation-view__activity-type">
                  {activity.type}
                </span>
                <span className="time-allocation-view__activity-cost">
                  -{activity.cost} point{activity.cost !== 1 ? 's' : ''}
                </span>
                {activity.regionId && (
                  <span className="time-allocation-view__activity-region">
                    ({activity.regionId})
                  </span>
                )}
                <span className="time-allocation-view__activity-time">
                  {new Date(activity.timestamp).toLocaleTimeString()}
                </span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
};

