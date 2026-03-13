interface SkeletonProps {
  width?: string;
  height?: string;
  variant?: 'text' | 'card' | 'chart';
  className?: string;
}

export default function Skeleton({ width, height, variant = 'text', className = '' }: SkeletonProps) {
  const base = 'animate-pulse bg-slate-200 rounded';

  if (variant === 'card') {
    return (
      <div className={`${base} rounded-xl ${className}`} style={{ width: width || '100%', height: height || '120px' }} />
    );
  }

  if (variant === 'chart') {
    return (
      <div className={`${base} rounded-xl ${className}`} style={{ width: width || '100%', height: height || '280px' }} />
    );
  }

  return (
    <div className={`${base} ${className}`} style={{ width: width || '100%', height: height || '16px' }} />
  );
}
