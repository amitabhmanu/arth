import React from 'react';

interface SkeletonLoaderProps {
  className?: string;
  width?: string | number;
  height?: string | number;
  rounded?: boolean;
  animate?: boolean;
}

export function SkeletonLoader({ 
  className = '', 
  width = '100%', 
  height = '1rem',
  rounded = false,
  animate = true
}: SkeletonLoaderProps) {
  const style: React.CSSProperties = {
    width: typeof width === 'number' ? `${width}px` : width,
    height: typeof height === 'number' ? `${height}px` : height,
  };

  return (
    <div
      className={`bg-gray-200 ${rounded ? 'rounded-full' : 'rounded'} ${animate ? 'animate-pulse' : ''} ${className}`}
      style={style}
      role="status"
      aria-label="Loading"
    >
      <span className="sr-only">Loading...</span>
    </div>
  );
}
