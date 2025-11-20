import React from 'react';
import { SkeletonLoader } from '@/ui/components/common/SkeletonLoader';

interface JournalEntrySkeletonProps {
  compact?: boolean;
}

export function JournalEntrySkeleton({ compact = false }: JournalEntrySkeletonProps) {
  if (compact) {
    return (
      <div className="p-3 border rounded-lg bg-gray-50 border-gray-200">
        <div className="flex items-start justify-between mb-2">
          <SkeletonLoader width="60%" height="1rem" />
          <SkeletonLoader width="60px" height="1.25rem" rounded />
        </div>
        <SkeletonLoader width="100%" height="0.875rem" className="mb-1" />
        <SkeletonLoader width="80%" height="0.875rem" className="mb-2" />
        <div className="flex items-center gap-2">
          <SkeletonLoader width="80px" height="0.75rem" />
          <SkeletonLoader width="60px" height="0.75rem" rounded />
          <SkeletonLoader width="60px" height="0.75rem" rounded />
        </div>
      </div>
    );
  }

  return (
    <div className="p-4 border rounded-lg bg-gray-50 border-gray-200">
      <div className="flex items-start justify-between mb-3">
        <SkeletonLoader width="70%" height="1.5rem" />
        <div className="flex gap-2">
          <SkeletonLoader width="80px" height="1.25rem" rounded />
          <SkeletonLoader width="60px" height="1.25rem" rounded />
        </div>
      </div>
      <SkeletonLoader width="100%" height="1rem" className="mb-2" />
      <SkeletonLoader width="95%" height="1rem" className="mb-2" />
      <SkeletonLoader width="90%" height="1rem" className="mb-3" />
      <div className="flex items-center justify-between">
        <div className="flex gap-2">
          <SkeletonLoader width="60px" height="1.25rem" rounded />
          <SkeletonLoader width="60px" height="1.25rem" rounded />
          <SkeletonLoader width="60px" height="1.25rem" rounded />
        </div>
        <SkeletonLoader width="100px" height="0.875rem" />
      </div>
    </div>
  );
}
