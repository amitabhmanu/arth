import React from 'react';
import { SkeletonLoader } from '@/ui/components/common/SkeletonLoader';

interface InsightCardSkeletonProps {
  compact?: boolean;
}

export function InsightCardSkeleton({ compact = false }: InsightCardSkeletonProps) {
  if (compact) {
    return (
      <div className="p-3 border rounded-lg bg-gray-50 border-gray-200">
        <div className="flex items-start justify-between mb-2">
          <SkeletonLoader width="80px" height="1.25rem" rounded />
          <SkeletonLoader width="50px" height="1rem" />
        </div>
        <SkeletonLoader width="100%" height="0.875rem" className="mb-1" />
        <SkeletonLoader width="85%" height="0.875rem" />
      </div>
    );
  }

  return (
    <div className="p-4 border rounded-lg bg-gray-50 border-gray-200">
      <div className="flex items-start justify-between mb-3">
        <div className="flex items-center gap-2">
          <SkeletonLoader width="100px" height="1.5rem" rounded />
          <SkeletonLoader width="120px" height="1rem" />
        </div>
        <SkeletonLoader width="60px" height="1.25rem" rounded />
      </div>
      <SkeletonLoader width="100%" height="1rem" className="mb-2" />
      <SkeletonLoader width="95%" height="1rem" className="mb-3" />
      <div className="mb-3 p-2 bg-gray-100 rounded">
        <SkeletonLoader width="100%" height="0.875rem" />
      </div>
      <div className="flex items-center justify-between">
        <div className="flex gap-2">
          <SkeletonLoader width="60px" height="1.25rem" rounded />
          <SkeletonLoader width="60px" height="1.25rem" rounded />
        </div>
        <SkeletonLoader width="100px" height="0.875rem" />
      </div>
    </div>
  );
}
